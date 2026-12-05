// Isolated ABI-only views. Do not link with other partial game definitions.
#include "frames_abi.h"

namespace std {
template<class Char> class char_traits;
template<class T> class allocator {
public:
    allocator();
    ~allocator();
};
template<class C, class Traits=char_traits<C>, class Alloc=allocator<C> >
class basic_string {
    C *storage;
public:
    basic_string();
    basic_string(const C *, const Alloc& = Alloc());
    ~basic_string();
    const C* c_str() const;
    unsigned find(const C*, unsigned=0) const;
    unsigned length() const;
    bool empty() const;
    int compare(const basic_string&) const;
    basic_string substr(unsigned=0, unsigned=~0u) const;
    basic_string& operator=(const basic_string&);
    basic_string& operator=(const C*);
};
typedef basic_string<char> string;
}

namespace cocos2d {
class CCObject {};
class CCString : public CCObject {
public:
    static CCString* create(const std::string&);
    static CCString* createWithFormat(const char*,...);
    const char* getCString() const;
};
class CCArray {
public:
    static CCArray* create();
    void addObject(CCObject*);
};
}
class GameObject {
public:
    static const char* keyToFrame(const char*);
    static const char* frameToKey(const char*);
};
extern "C" int atoi(const char*);
// Local helpers implementing old libstdc++ string equality.
extern "C" bool gd10_scene_string_equal(const std::string& lhs, const std::string& rhs) {
    return lhs.compare(rhs)==0;
}
extern "C" bool gd10_object_string_equal(const std::string& lhs, const std::string& rhs) {
    return lhs.compare(rhs)==0;
}

#define FRAME_LITERAL(id,address,name) \
    static const char frame_##id[] __attribute__((section(".gd_frame_" #id))) = name;
GD10_FRAME_MAP(FRAME_LITERAL)
#undef FRAME_LITERAL
static const char decimalFormat[] __attribute__((section(".gd_frame_format"))) = "%i";

const char* GameObject::keyToFrame(const char* input) {
    int key = atoi(input);
    switch (key) {
#define FRAME_CASE(id,address,name) case id: return frame_##id;
    GD10_FRAME_MAP(FRAME_CASE)
#undef FRAME_CASE
    default: return input;
    }
}

const char* GameObject::frameToKey(const char* input) {
    int key = 0;
#define FRAME_COMPARE(id,address,name) \
    if (gd10_object_string_equal(std::string(input),std::string(frame_##id))) { key=id; } else
    GD10_FRAME_MAP(FRAME_COMPARE)
#undef FRAME_COMPARE
    { return input; }
    return cocos2d::CCString::createWithFormat(decimalFormat,key)->getCString();
}

// Identical translation-unit-local splitters share source, but have independent
// original entries and empty literals. Delimiter searches use the full string;
// advancing exactly one byte after the match is original 1.0 behavior.
static const char sceneEmpty[] __attribute__((section(".gd_scene_token_empty"))) = "";
static const char objectEmpty[] __attribute__((section(".gd_object_token_empty"))) = "";

#define FRAME_TOKENIZER(name,empty_literal) \
extern "C" cocos2d::CCArray* name(const char* input,const char* separator) { \
    cocos2d::CCArray* result=cocos2d::CCArray::create(); \
    std::string remaining(input); \
    while (!remaining.empty() && remaining.length()!=0) { \
        std::string token; \
        unsigned at=remaining.find(separator,0); \
        if (at!=~0u) { \
            token=remaining.substr(0,at); \
            remaining=remaining.substr(at+1,remaining.length()); \
        } else { \
            token=remaining; \
            remaining=empty_literal; \
        } \
        result->addObject(cocos2d::CCString::create(token.c_str())); \
    } \
    return result; \
}
FRAME_TOKENIZER(gd10_split_scene_records,sceneEmpty)
FRAME_TOKENIZER(gd10_split_object_fields,objectEmpty)
#undef FRAME_TOKENIZER
