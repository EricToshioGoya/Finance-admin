"""Typed errors of the categories module; codes are translated by the frontend."""

from app.shared.domain.errors import DomainError


class CategoryNameInvalidError(DomainError):
    """RB-04: name must have 1 to 40 characters."""

    code = "categories.name_invalid"
    status = 422

    def __init__(self) -> None:
        super().__init__(field_errors={"name": self.code})


class CategoryNameTakenError(DomainError):
    """RB-04: another category of the same kind already has this name."""

    code = "categories.name_taken"
    status = 409

    def __init__(self) -> None:
        super().__init__(field_errors={"name": self.code})


class CategoryNotFoundError(DomainError):
    """Unknown category or category of another workspace (RB-03)."""

    code = "categories.not_found"
    status = 404

    def __init__(self, field: str | None = None) -> None:
        super().__init__(field_errors={field: self.code} if field else None)


class CategoryInUseError(DomainError):
    """RF-04.2, RB-05: a category with linked records cannot be deleted."""

    code = "categories.in_use"
    status = 409


class CategoryOrderMismatchError(DomainError):
    """RF-02.6: the new order must list every category of the kind exactly once."""

    code = "categories.order_mismatch"
    status = 422

    def __init__(self) -> None:
        super().__init__(field_errors={"ids": self.code})


class CategoryKindMismatchError(DomainError):
    """RB-06: records move only between categories of the same kind."""

    code = "categories.kind_mismatch"
    status = 422

    def __init__(self, field: str = "targetId") -> None:
        super().__init__(field_errors={field: self.code})


class SameCategoryError(DomainError):
    code = "categories.same_category"
    status = 422

    def __init__(self) -> None:
        super().__init__(field_errors={"targetId": self.code})


class CategoryArchivedError(DomainError):
    """RB-05: an archived category cannot be chosen for new records."""

    code = "categories.archived"
    status = 422

    def __init__(self, field: str = "targetId") -> None:
        super().__init__(field_errors={field: self.code})
