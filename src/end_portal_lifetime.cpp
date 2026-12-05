// This translation unit models only the complete and deleting object ABI
// entries, including the secondary color/texture vptr address points.
#include "vslots.h"

namespace end_lifetime_abi {
class SpritePrimary {
    unsigned char state[0x128-4];
public:
    virtual ~SpritePrimary();
    CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f)
    ROW(1) ROW(2) ROW(3) ROW(4) ROW(5) ROW(6) ROW(7) ROW(8) ROW(9)
    CELL(a,0) CELL(a,1) CELL(a,2) CELL(a,3) CELL(a,4) CELL(a,5) CELL(a,6)
};
class SpriteColor {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3)
};
class SpriteTexture {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5)
};
}
class GameObject : public end_lifetime_abi::SpritePrimary,
                   public end_lifetime_abi::SpriteColor, public end_lifetime_abi::SpriteTexture {
    unsigned char state[0x318-0x130];
public:
    GameObject();
    virtual ~GameObject();
};
class EndPortalObject : public GameObject {
    void* sprite;
public:
    EndPortalObject();
    virtual ~EndPortalObject();
};
EndPortalObject::EndPortalObject() {}
EndPortalObject::~EndPortalObject() {}
