"""Shared defensive validation for runtime local-slot operations."""


def checked_local_type(index, local_types, error_type):
    """Return the declared local type after strict, bool-safe bounds checking."""
    if type(index) is not int or not 0 <= index < len(local_types):
        raise error_type("Invalid local slot")
    return local_types[index]


def validate_local_value(value, expected_type, error_type, *, operation):
    """Validate initialization and exact Int/Bool representation for a local."""
    if value is None:
        if operation == "kill":
            raise error_type("Kill of uninitialized local")
        raise error_type("Read of uninitialized local")
    if expected_type == "Int":
        valid = type(value) is int and -(2 ** 63) <= value <= (2 ** 63) - 1
    elif expected_type == "Bool":
        valid = type(value) is bool
    else:
        valid = False
    if not valid:
        if operation == "store":
            raise error_type("Stored value has wrong local type")
        raise error_type("Local value has wrong declared type")
    return value
