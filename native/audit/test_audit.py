import unittest

from audit import category, duplicate_kind, parse_nm


class Classification(unittest.TestCase):
    def test_runtime_symbol_table(self):
        rows = "file.o:\n_Z3foov T 20 12\nfoo@@GLIBC_2.2.5 W 31 12\nmissing U\n"
        self.assertEqual(list(parse_nm(rows)), [("_Z3foov","T"),("foo","W"),("missing","U")])

    def test_unresolved_domains(self):
        cases = [
            ("_ZN7cocos2d6CCNode7slot_2Ev","cocos2d::CCNode::slot_2()",[],"abi_scaffold"),
            ("_ZTV19AllocatedGameObject","vtable for AllocatedGameObject",[],"abi_scaffold"),
            ("_ZTV9PlayLayer","vtable for PlayLayer",[],"type_abi"),
            ("__aeabi_fadd","__aeabi_fadd",[],"compiler_runtime"),
            ("_ZNKSs4findEPKcj","std::basic_string<char>::find(char const*, unsigned int) const",[],"cpp_runtime"),
            ("roundf","roundf",["libm.so.6"],"c_runtime"),
            ("__android_log_write","__android_log_write",[],"platform"),
            ("_ZN7cocos2d8CCSprite6createEv","cocos2d::CCSprite::create()",[],"engine"),
            ("_ZN9PlayLayer8showHintEv","PlayLayer::showHint()",[],"game_unimplemented_or_signature"),
            ("_ZN9PlayLayer6createEPN7cocos2d6CCNodeE","PlayLayer::create(cocos2d::CCNode*)",[],"game_unimplemented_or_signature"),
            ("gd10_chart_stereoMadness","gd10_chart_stereoMadness",[],"reference_data"),
            ("gd10_object_string_equal","gd10_object_string_equal",[],"reference_helpers"),
        ]
        for mangled,demangled,providers,kind in cases:
            with self.subTest(symbol=mangled):
                self.assertEqual(category(mangled,demangled,providers),kind)

    def test_duplicate_providers_are_not_all_odr_collisions(self):
        self.assertEqual(duplicate_kind("foo",{"a":"T","b":"T"}),"strong_collision")
        self.assertEqual(duplicate_kind("foo",{"a":"T","b":"W"}),"strong_with_coalescible")
        self.assertEqual(duplicate_kind("_ZTV2CC",{"a":"V","b":"V"}),"coalescible_type_metadata")
        self.assertEqual(duplicate_kind("foo",{"a":"W","b":"W"}),"coalescible_function_or_data")


if __name__ == "__main__":
    unittest.main()
