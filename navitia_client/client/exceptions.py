class NavitiaError(Exception):
    """Base class for errors returned by the Navitia API."""


class NavitiaAccessTokenMissingError(NavitiaError):
    pass


class NavitiaForbiddenAccessError(NavitiaError):
    pass


class NavitiaUnknownObjectError(NavitiaError):
    pass


class NavitiaUnableToParseError(NavitiaError):
    pass


class NavitiaNotFoundError(NavitiaError):
    pass
