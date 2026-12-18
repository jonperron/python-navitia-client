# Few tips on API usage

## How to write a resource path ?

A `resource_path` is the combination of a kind of resource and its id.

For example, the `resource_path` of a line will be `line/line:foo`.

A leading or trailing `/` is ignored (`/lines/line:foo/` is read as `lines/line:foo`),
but an empty, `.` or `..` segment inside the path raises a `ValueError`.
