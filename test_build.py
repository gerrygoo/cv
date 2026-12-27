import unittest

from build import render

NOTE = """---
tags: [cv]
---
# Ana <A>
Engineer

- [me](mailto:a@b.c)

## Work
### Acme & Co
*01/20 - 02/21*
Did **things** in C#. %%todo%%

## Not on the website
- 555 1234
"""


class Build(unittest.TestCase):
    def test_renders(self):
        page = render(NOTE)
        for s in ("<title>Ana &lt;A&gt; - CV</title>", "<h3>Acme &amp; Co</h3>\n<p><em>01/20 - 02/21</em></p>\n<p>Did <strong>things</strong> in C#.",
                  '<li><a href="mailto:a@b.c">me</a></li>'):
            self.assertIn(s, page)

    def test_private_lines_and_comments_stay_out(self):
        page = render(NOTE)
        for s in ("555", "Not on the website", "todo", "tags"):
            self.assertNotIn(s, page)

    def test_refuses_without_the_private_heading(self):
        with self.assertRaises(ValueError):
            render(NOTE.replace("## Not on the website", "## Private"))

    def test_no_script_links(self):
        self.assertNotIn("<a href=\"javascript", render(NOTE.replace("mailto:a@b.c", "javascript:x")))


if __name__ == "__main__":
    unittest.main()
