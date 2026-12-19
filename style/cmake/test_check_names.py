#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 techoraye
# SPDX-License-Identifier: GPL-2.0-or-later
"""Tests for check_names.py on small made-up trees."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_names  # noqa: E402

GOOD = {
    "kstyle/slate.json": '{ "Keys": [ "Slate" ] }',
    "kstyle/slate.kcfg": '<kcfgfile name="slaterc"/>\n<group name="Common"/>\n<group name="Style"/>',
    "kstyle/slate.themerc": "[KDE]\nWidgetStyle=Slate\nConfigPage=kstyle_config/slatestyleconfig\n",
    "kstyle/slatepropertynames.cpp": 'const char forceFrame[] = "_breeze_force_frame";',
    "kstyle/config/CMakeLists.txt": 'add_definitions(-DTRANSLATION_DOMAIN=\\"slate_style_config\\")',
    "kdecoration/CMakeLists.txt": 'add_definitions(-DTRANSLATION_DOMAIN="slate_decoration")\n'
                                  "    OUTPUT_NAME org.slate.decoration\n",
    "kdecoration/slate.json": '{"KPlugin": {"Name": "Slate"}, "X-KDE-ConfigModule": "kcm_slatedecoration"}',
    "kdecoration/slatesettingsdata.kcfg": '<kcfgfile name="slaterc"/>\n<group name="Common"/>\n<group name="Windeco"/>',
    "kdecoration/slatesettingsprovider.cpp": 'openConfig(QStringLiteral("slaterc"))',
    "kdecoration/config/slateconfigwidget.cpp": 'openConfig(QStringLiteral("slaterc"))',
    "kdecoration/config/kcm_slatedecoration.json": '{"KPlugin": {"Name": "Slate Window Decoration"}}',
    "libslate-common/slateboxshadowrenderer.h": "namespace Slate {}",
    "po/fr/slate_decoration.po": 'msgid "x"',
    "po/fr/slate_style_config.po": 'msgid "x"',
    # documentation may name the base it comes from
    "README.md": "Forked from Breeze.",
    "UPSTREAM": "Imported from KDE Breeze 6.6.5",
    "cmake/import_upstream.py": "breeze",
}


class CheckNames(unittest.TestCase):
    def tree(self, files):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        for rel, text in files.items():
            path = os.path.join(d.name, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        return d.name

    def test_good_tree_passes(self):
        self.assertEqual(check_names.problems(self.tree(GOOD)), [])

    def test_leftover_word_in_code(self):
        files = dict(GOOD)
        files["kstyle/slatestyle.cpp"] = "namespace Breeze {}"
        found = check_names.problems(self.tree(files))
        self.assertEqual(len(found), 1)
        self.assertIn("kstyle/slatestyle.cpp:1", found[0])

    def test_leftover_word_in_file_name(self):
        files = dict(GOOD)
        files["kstyle/breezehelper.h"] = "namespace Slate {}"
        found = check_names.problems(self.tree(files))
        self.assertTrue(any("kstyle/breezehelper.h" in p for p in found))

    def test_unquoted_property_prefix_is_not_allowed(self):
        files = dict(GOOD)
        files["kstyle/x.cpp"] = "int _breeze_thing = 0;"
        self.assertEqual(len(check_names.problems(self.tree(files))), 1)

    def test_style_key_must_be_slate(self):
        files = dict(GOOD)
        files["kstyle/slate.json"] = '{ "Keys": [ "Fusion" ] }'
        self.assertTrue(any("style key" in p for p in check_names.problems(self.tree(files))))

    def test_decoration_reads_the_shared_config_file(self):
        files = dict(GOOD)
        files["kdecoration/slatesettingsprovider.cpp"] = 'openConfig(QStringLiteral("slatedecorationrc"))'
        self.assertTrue(any("decoration reads slaterc" in p for p in check_names.problems(self.tree(files))))

    def test_a_group_split_over_two_files_is_found(self):
        # the style would read shadow settings nobody ever writes
        files = dict(GOOD)
        files["kdecoration/slatesettingsdata.kcfg"] = (
            '<kcfgfile name="slatedecorationrc"/>\n<group name="Common"/>\n<group name="Windeco"/>')
        found = check_names.problems(self.tree(files))
        self.assertTrue(any(p.startswith("group [Common]") for p in found), found)
        self.assertFalse(any(p.startswith("group [Windeco]") for p in found), found)

    def test_missing_plugin_id(self):
        files = dict(GOOD)
        files["kdecoration/CMakeLists.txt"] = 'add_definitions(-DTRANSLATION_DOMAIN="slate_decoration")\n'
        self.assertTrue(any("org.slate.decoration" in p for p in check_names.problems(self.tree(files))))

    def test_comments_may_say_where_the_code_comes_from(self):
        files = dict(GOOD)
        files["kstyle/slatestyle.cpp"] = ("/* started from Breeze */\n"
                                         "namespace Slate {} // was Breeze\n")
        files["kstyle/CMakeLists.txt"] = "# Breeze builds this too\nadd_library(slate6)\n"
        files["kdecoration/config/ui/x.ui"] = "<!-- Breeze --><ui/>\n"
        self.assertEqual(check_names.problems(self.tree(files)), [])

    def test_code_after_a_comment_marker_is_still_checked(self):
        files = dict(GOOD)
        files["kstyle/slatestyle.cpp"] = "// note\nnamespace Breeze {}\n"
        found = check_names.problems(self.tree(files))
        self.assertEqual(len(found), 1)
        # the line number is the one in the file, comments included
        self.assertIn("kstyle/slatestyle.cpp:2", found[0])

    def test_a_marker_inside_a_string_does_not_hide_the_rest(self):
        files = dict(GOOD)
        files["kstyle/slatehelper.cpp"] = 'icon("a//b"); open("breezerc");\n'
        self.assertEqual(len(check_names.problems(self.tree(files))), 1)

    def test_the_word_in_a_file_name_is_found_even_in_a_comment_only_file(self):
        files = dict(GOOD)
        files["kstyle/breeze.cpp"] = "// nothing\n"
        self.assertTrue(any("kstyle/breeze.cpp" in p for p in check_names.problems(self.tree(files))))

    def test_a_cmake_build_folder_in_the_tree_is_left_out(self):
        # cmake -B build inside style/: the binaries keep the widget
        # property names, which is right, and must not fail the check.
        files = dict(GOOD)
        files["build/CMakeCache.txt"] = "CMAKE_PROJECT_NAME:STATIC=slate\n"
        files["build/bin/breeze-leftover.txt"] = "namespace Breeze {}"
        files["kstyle/out/CMakeCache.txt"] = ""
        files["kstyle/out/x.cpp"] = "namespace Breeze {}"
        self.assertEqual(check_names.problems(self.tree(files)), [])

    def test_a_folder_named_build_without_a_cmake_cache_is_still_checked(self):
        files = dict(GOOD)
        files["build/x.cpp"] = "namespace Breeze {}"
        found = check_names.problems(self.tree(files))
        self.assertEqual(len(found), 1)
        self.assertIn("build/x.cpp:1", found[0])


if __name__ == "__main__":
    unittest.main()
