# Kit compatibility

The active [Go module](../go.mod) imports the shared kit through its v2
module path. The earlier v1.22.0 build used local copies of the theme
styles, icon partial and hub branding. These three copies and the temporary
manifest were retired together. The [compatibility test](../tests/test_kit_compatibility.py)
checks that the historical files stay out of current builds.

After a module update, run the checks in the [build workflow](../.github/workflows/pages.yml).
The HTML checks cover local links, anchors, downloads and agreement between
the analytics configuration and the rendered privacy page. The browser
suite intercepts the external analytics script during reader tests.
