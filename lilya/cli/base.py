from __future__ import annotations

import argparse
import os
import sys
from abc import ABC, abstractmethod
from typing import Any, Final

import lilya
from lilya.cli.exceptions import DirectiveError
from lilya.cli.parsers import DirectiveParser
from lilya.cli.terminal.print import Print
from lilya.compat import is_async_callable

printer = Print()


class BaseDirective(ABC):
    """The base class from which all directrives derive"""

    __is_custom_directive__: Final[bool] = True
    __display_in_cli__: bool = True

    help: str = ""

    def get_version(self) -> str:
        """
        Returns the current version of Lilya.
        """
        return lilya.__version__

    def add_arguments(self, parser: type[argparse.ArgumentParser]) -> Any:  # noqa
        """
        Entrypoint for directives and custom arguments
        """
        ...

    def create_parser(self, name: str, subdirective: str, **kwargs: Any) -> DirectiveParser:
        parser = DirectiveParser(
            prog=f"{os.path.basename(name)} {subdirective}",
            description=self.help,
            **kwargs,
        )
        self.add_arguments(parser)  # type: ignore
        return parser

    async def execute_from_command(self, *args) -> None:
        """
        Executes dynamically the directive from the command line and passing the parameters
        """
        position = len(sys.argv) - len(args) - 1
        program_name = " ".join(value for value in sys.argv[:position])
        parser = self.create_parser(program_name, sys.argv[position])

        options = parser.parse_args(args)
        cmd_options = vars(options)

        # Move positional args out of options to mimic legacy optparse
        args = cmd_options.pop("args", ())
        try:
            await self.run(*args, **cmd_options)
        except DirectiveError as e:
            printer.write_error(f"{e.__class__.__name__}: {e}")
            sys.exit(e.returncode)

    execute_from_command._pass_args = True

    async def run(self, *args: Any, **options: Any) -> Any:
        """
        Executes the handle()
        """
        if not is_async_callable(self.handle):
            output = self.handle(*args, **options)
        else:
            output = await self.handle(*args, **options)
        if output:
            printer.write_info(output)
        return output

    @abstractmethod
    def handle(self, *args: Any, **options: Any) -> Any:
        """The logic of the directive. Subclasses must implement this method"""
        raise NotImplementedError("subclasses of BaseDirective must provide a handle() method.")
