#ifndef GD10_OBJECT_SETUP_ABI_H
#define GD10_OBJECT_SETUP_ABI_H
#include "vslots.h"

// Partial ARM views used only by the object setup verification unit.
namespace std {
template<class C> class char_traits;
template<class C> class allocator {
public:
    allocator();
    ~allocator();
};
template<class C,class Traits=char_traits<C>,class Alloc=allocator<C> >
class basic_string {
    C* storage;
public:
    basic_string(const basic_string&);
    basic_string(const C*,const Alloc& = Alloc());
    ~basic_string();
    unsigned find(const C*,unsigned=0) const;
};
typedef basic_string<char> string;
}
namespace cocos2d {
class CCPoint {
    unsigned char state[32];
public:
    CCPoint(float,float);
    CCPoint& operator=(const CCPoint&);
    ~CCPoint();
};
enum tCCPositionType { kCCPositionTypeFree,kCCPositionTypeRelative,kCCPositionTypeGrouped };
class CCParticleSystem {
public:
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4) ROW(5) ROW(6) ROW(7) ROW(8)
    CELL(9,0) CELL(9,1) CELL(9,2) CELL(9,3) CELL(9,4)
    CELL(9,5) CELL(9,6) CELL(9,7) CELL(9,8) CELL(9,9)
    CELL(9,a) CELL(9,b) CELL(9,c) CELL(9,d)
    virtual void setPositionType(tCCPositionType);
};
class CCParticleSystemQuad : public CCParticleSystem {};
}
class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4) ROW(5)
    CELL(6,0) CELL(6,1) CELL(6,2) CELL(6,3) CELL(6,4) CELL(6,5)
    virtual bool getEditMode() const;
    static GameManager* sharedState();
};
class GameObject {
    unsigned char initial[0x270];
    bool editorOnly;
    bool tracksState;
    unsigned char gap272[2];
    float collisionWidth,collisionHeight;
    unsigned char gap27c[0x284-0x27c];
    cocos2d::CCPoint particleOffset;
    float scaleModX,scaleModY;
    unsigned char gap2ac[4];
    unsigned objectType;
    unsigned char gap2b4[4];
    bool shouldSpawn;
    unsigned char gap2b9[0x2dc-0x2b9];
    std::string frame;
    bool blendAdditive;
    bool usePlayerColor;
    bool disabled;
    unsigned char gap2e3[0x2f8-0x2e3];
    bool invisible;
    unsigned char gap2f9[0x308-0x2f9];
    int objectKey;
    bool dontTransform;
    unsigned char gap30d[3];
    int objectZ;
public:
    cocos2d::CCParticleSystemQuad* createAndAddParticle(const char*,int);
    void customSetup();
    void setupTypeFromFrame(const char*);
};
#endif
