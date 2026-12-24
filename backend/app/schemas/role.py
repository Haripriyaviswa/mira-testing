from pydantic import BaseModel, ConfigDict, Field, field_validator


class PermissionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    description: str | None = None


class RoleSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class RoleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str | None = None
    is_system: bool
    permissions: list[PermissionRead]


class RoleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    description: str | None = Field(default=None, max_length=255)
    permission_ids: list[int] = []

    @field_validator("name")
    @classmethod
    def _strip(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Role name must be at least 2 characters")
        return v


class RolePermissionsUpdate(BaseModel):
    permission_ids: list[int]
