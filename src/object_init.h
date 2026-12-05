#ifndef GD10_OBJECT_INIT_H
#define GD10_OBJECT_INIT_H
#include "vslots.h"

// Independent ARM layout; engine excerpts are declarations, not definitions.
namespace std {
template<class Char> class char_traits;
template<class T> class allocator {
public:
    allocator();
    ~allocator();
};
template<class Char, class Traits=char_traits<Char>, class Allocator=allocator<Char> >
class basic_string {
    Char* storage;
public:
    basic_string();
    basic_string(const Char*,const Allocator& = Allocator());
    ~basic_string();
    basic_string& operator=(const Char*);
};
typedef basic_string<char> string;
}

namespace object_init_abi {
class SpriteTexture {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3)
};
class SpriteColor {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5)
};
class SpritePrimary {
    unsigned char state[0x128-4];
public:
    CELL(0,0)
    virtual ~SpritePrimary();
    CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e)
    virtual void setScaleX(float);
    CELL(1,0)
    virtual void setScaleY(float);
    CELL(1,2) CELL(1,3) CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7)
    CELL(1,8) CELL(1,9) CELL(1,a) CELL(1,b) CELL(1,c) CELL(1,d) CELL(1,e) CELL(1,f)
    ROW(2) ROW(3) ROW(4) ROW(5) ROW(6) ROW(7) ROW(8) ROW(9)
    CELL(a,0) CELL(a,1) CELL(a,2) CELL(a,3) CELL(a,4) CELL(a,5) CELL(a,6)
};
}
namespace cocos2d {
class CCPoint {
    unsigned char coordinates[32];
public:
    CCPoint();
    ~CCPoint();
};
struct CCRect {
    unsigned char state[80];
    float width,height;
};
struct _ccColor3B { unsigned char r,g,b; };
class CCObject {
public:
    void release();
};
class CCSprite : public object_init_abi::SpritePrimary,
                 public object_init_abi::SpriteTexture,
                 public object_init_abi::SpriteColor {
public:
    CCSprite();
    virtual ~CCSprite();
    bool initWithSpriteFrameName(const char*);
    const CCRect& getTextureRect();
};
class CCString {
public:
    static CCString* createWithFormat(const char*,...);
    const char* getCString() const;
};
}

class ObjectManager {
public:
    static ObjectManager* instance();
    void* getDefinition(const char*);
};
class GameObject : public cocos2d::CCSprite {
    unsigned char unknown130[0x26c-0x130];
    cocos2d::CCObject* glow;
    unsigned char unknown270[4];
    float textureWidth,textureHeight;
    bool hasGlow;
    unsigned char unknown27d[3];
    cocos2d::CCObject* particles;
    cocos2d::CCPoint localOffset;
    float scaleModX,scaleModY;
    int objectID;
    unsigned char unknown2b0[8];
    bool shouldSpawn;
    unsigned char unknown2b9[3];
    cocos2d::CCPoint startPosition;
    std::string frame;
    unsigned char unknown2e0[4];
    float startRotation,startScaleX,startScaleY;
    unsigned char unknown2f0[0x2fc-0x2f0];
    int enterEffect;
    cocos2d::_ccColor3B tint;
    unsigned char unknown303;
    float tintDuration;
    unsigned char unknown308[8];
    int objectZ;
    unsigned char unknown314[4];
public:
    GameObject();
    virtual ~GameObject();
    bool init(const char*);
};
#endif
