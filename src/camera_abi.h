#ifndef GD10_CAMERA_ABI_H
#define GD10_CAMERA_ABI_H
#include "vslots.h"

// Partial 32-bit receiver and value layouts used by the camera translation unit.
namespace cocos2d {
class CCPoint {
    unsigned char inherited[24];
public:
    float x,y;
    CCPoint(float,float);
    CCPoint(const CCPoint&);
    CCPoint& operator=(const CCPoint&);
    ~CCPoint();
};
class CCSize {
    unsigned char inherited[24];
public:
    float width,height;
    ~CCSize();
};
class CCCamera {
public:
    void setCenterXYZ(float,float,float);
    void setEyeXYZ(float,float,float);
};
class CCNode {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    virtual const CCPoint& getPosition();
    virtual void setPosition(const CCPoint&);
    CELL(1,4)
    CELL(1,5)
    CELL(1,6)
    CELL(1,7)
    CELL(1,8)
    virtual CCCamera* getCamera();
};
class CCLayer : public CCNode {};
class CCParticleSystemQuad : public CCNode {};
class CCSprite {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    CELL(1,2)
    virtual void setPosition(const CCPoint&);
};
class CCEGLView {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    virtual float getScreenLeft();
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCEGLView* getOpenGLView();
    CCSize getWinSize();
};
}
class EndPortalObject {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    virtual const cocos2d::CCPoint& getPosition();
};
class PlayerObject {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    virtual const cocos2d::CCPoint& getPosition();
    CELL(1,3)
    CELL(1,4)
    CELL(1,5)
    CELL(1,6)
    CELL(1,7)
    CELL(1,8)
    CELL(1,9)
    CELL(1,a)
    CELL(1,b)
    CELL(1,c)
    CELL(1,d)
    CELL(1,e)
    CELL(1,f)
    ROW(2)
    ROW(3)
    ROW(4)
    ROW(5)
    ROW(6)
    ROW(7)
    ROW(8)
    ROW(9)
    CELL(a,0)
    CELL(a,1)
    CELL(a,2)
    CELL(a,3)
    CELL(a,4)
    CELL(a,5)
    CELL(a,6)
    virtual bool getFlyMode() const;
    virtual bool getGravityFlipped() const;
    CELL(a,9)
    CELL(a,a)
    CELL(a,b)
    CELL(a,c)
    CELL(a,d)
    CELL(a,e)
    CELL(a,f)
    CELL(b,0)
    CELL(b,1)
    CELL(b,2)
    virtual cocos2d::CCPoint getLastGroundPos() const;
};

class PlayLayer {
    unsigned char _base[0x13c];
    float shipCameraY;
    unsigned char _140[0x14c-0x140];
    EndPortalObject* endPortal;
    unsigned char _150[8];
    cocos2d::CCSprite *background,*ground;
    unsigned char _160[0x170-0x160];
    cocos2d::CCLayer* groundLayer;
    unsigned char _174[8];
    float groundWidth,backgroundWidth;
    unsigned char _184[0x1a4-0x184];
    cocos2d::CCParticleSystemQuad* glitter;
    unsigned char _1a8[0x1b5-0x1a8];
    bool clampStartX,tweeningX,tweeningY;
    unsigned char _1b8[0x1cc-0x1b8];
    float endPortalX;
    unsigned char _1d0[8];
    bool shaking;
    unsigned char _1d9[3];
    float shakeAmount;
    unsigned char _1e0[0x1ec-0x1e0];
    PlayerObject* player;
    unsigned char _1f0[4];
    cocos2d::CCPoint cameraPosition;
    unsigned char _214[0x220-0x214];
    cocos2d::CCLayer* gameLayer;
public:
    void updateCamera(float);
    void moveCameraToPos(cocos2d::CCPoint);
};
#endif
