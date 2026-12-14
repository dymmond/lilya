from typing import Literal, Self

from pydantic import AnyUrl, Field, model_validator

from lilya.contrib.openapi.enums import APIKeyIn, SecuritySchemeType
from lilya.contrib.security.base import OAuthFlows, SecurityScheme

__all__ = ["APIKey", "HTTPBase", "HTTPBearer", "OAuth2", "OpenIdConnect", "OAuthFlows"]


class APIKey(SecurityScheme):
    type: Literal["apiKey", "http", "mutualTLS", "oauth2", "openIdConnect"] = Field(
        default=SecuritySchemeType.apiKey.value,
        alias="type",
    )
    param_in: APIKeyIn = Field(alias="in")
    name: str | None = Field(default=None)

    @model_validator(mode="after")
    def _require_name(self) -> Self:
        if self.name is None:
            raise ValueError("`name` is required for apiKey security schemes.")
        return self


class HTTPBase(SecurityScheme):
    type: Literal["apiKey", "http", "mutualTLS", "oauth2", "openIdConnect"] = Field(
        default=SecuritySchemeType.http.value,
        alias="type",
    )
    scheme: str | None = Field(default=None)

    @model_validator(mode="after")
    def _require_scheme(self) -> Self:
        if self.scheme is None:
            raise ValueError("`scheme` is required for http security schemes.")
        return self


class HTTPBearer(HTTPBase):
    scheme: str | None = "bearer"
    bearerFormat: str | None = None

    @model_validator(mode="after")
    def _validate_bearer(self) -> Self:
        if self.scheme != "bearer":
            raise ValueError("`scheme` must be 'bearer' for HTTPBearer.")
        return self


class OAuth2(SecurityScheme):
    type: Literal["apiKey", "http", "mutualTLS", "oauth2", "openIdConnect"] = Field(
        default=SecuritySchemeType.oauth2.value, alias="type"
    )
    flows: OAuthFlows | None = Field(default=None)

    @model_validator(mode="after")
    def _require_flows(self) -> Self:
        if self.flows is None:
            raise ValueError("`flows` is required for oauth2 security schemes.")
        return self


class OpenIdConnect(SecurityScheme):
    type: Literal["apiKey", "http", "mutualTLS", "oauth2", "openIdConnect"] = Field(
        default=SecuritySchemeType.openIdConnect.value, alias="type"
    )
    openIdConnectUrl: AnyUrl | str | None = Field(default=None)

    @model_validator(mode="after")
    def _require_url(self) -> Self:
        if self.openIdConnectUrl is None:
            raise ValueError("`openIdConnectUrl` is required for openIdConnect security schemes.")
        return self
