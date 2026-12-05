#ifndef GD1_SHIP_VISUAL_ABI_H
#define GD1_SHIP_VISUAL_ABI_H

#include "vslots.h"

// Isolated 32-bit receiver views for the original ship portal and mask motion.
namespace cocos2d {
struct _ccColor3B { unsigned char r,g,b; };
typedef _ccColor3B ccColor3B;
class CCPoint {
    unsigned char inherited[0x18];
public:
    float x, y;
    CCPoint(float,float);
    CCPoint(const CCPoint&);
    ~CCPoint();
};
class CCSize {
    unsigned char inherited[0x18];
public:
    float width, height;
    ~CCSize();
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCSize getWinSize();
};

class CCAction {};
class CCActionInterval : public CCAction {};
class CCMoveTo : public CCActionInterval {
public:
    static CCMoveTo* create(float,const CCPoint&);
};
class CCEaseInOut : public CCActionInterval {
public:
    static CCEaseInOut* create(CCActionInterval*,float);
};
class CCFadeIn : public CCActionInterval {
public:
    static CCFadeIn* create(float);
};
class CCNode {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5)
    CELL(0,6) CELL(0,7) CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c)
    virtual void setRotation(float);                         // +0x34
    CELL(0,e) CELL(0,f)
    CELL(1,0)
    virtual void setScaleY(float);                           // +0x44
    virtual const CCPoint& getPosition();                     // +0x48
    virtual void setPosition(const CCPoint&);                 // +0x4c
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8) CELL(1,9)
    CELL(1,a) CELL(1,b) CELL(1,c)
    virtual void setVisible(bool);                           // +0x74
    CELL(1,e) CELL(1,f)
    ROW(2) ROW(3)
    void stopAllActions();
    CCAction* runAction(CCAction*);
};
class CCLayer : public CCNode {};
class CCSprite : public CCNode {
public:
    virtual void setPosition(const CCPoint&);
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5)
    CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a)
    virtual void setOpacity(unsigned char);                 // +0x12c
    CELL(4,c) CELL(4,d) CELL(4,e) CELL(4,f)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3)
    virtual void setScale(float);                            // +0x150
    CELL(5,5) CELL(5,6) CELL(5,7) CELL(5,8) CELL(5,9) CELL(5,a)
    CELL(5,b) CELL(5,c) CELL(5,d) CELL(5,e) CELL(5,f)
};
class CCParticleSystem : public CCNode {
public:
    void resetSystem();
    void stopSystem();
};
class CCParticleSystemQuad : public CCParticleSystem {};

}

class GameObject : public cocos2d::CCSprite {};
class PlayerObject : public GameObject {
    unsigned char unknown004[0x324-4];
    cocos2d::CCSprite *primaryIcon;
    unsigned char unknown328[4];
    cocos2d::CCSprite *shipIcon;
    unsigned char unknown330[0x350 - 0x330];
    bool resetting;
    unsigned char unknown351;
    bool canJump;
    unsigned char unknown353[2];
    bool jumpVisual;
    unsigned char unknown356[4];
    bool thrustParticleActive;
    unsigned char unknown35b[0x368 - 0x35b];
    double yVelocity;
    unsigned char unknown370[0x3b4 - 0x370];
    cocos2d::CCParticleSystemQuad *shipExhaust, *shipThrust, *trailParticle;
    unsigned char unknown3c0[0x3cc - 0x3c0];
    bool flying, gravityFlipped;
    unsigned char unknown3ce[0x414 - 0x3ce];
    bool onGround;
public:
    ROW(6) ROW(7) ROW(8) ROW(9)
    CELL(a,0) CELL(a,1) CELL(a,2) CELL(a,3) CELL(a,4) CELL(a,5) CELL(a,6)
    CELL(a,7) CELL(a,8) CELL(a,9) CELL(a,a) CELL(a,b) CELL(a,c)
    virtual void setPortalP(cocos2d::CCPoint);                // +0x2b4
    CELL(a,e) CELL(a,f)
    CELL(b,0) CELL(b,1) CELL(b,2) CELL(b,3) CELL(b,4) CELL(b,5) CELL(b,6)
    virtual void setPortalObject(GameObject*);                // +0x2dc
    void toggleFlyMode(bool);
    void stopRotation();
    void removePendingCheckpoint();
    void deactivateParticle();
    void spawnPortalCircle(cocos2d::ccColor3B,float);
    void activateStreak();
    void deactivateStreak();
    void runRotateAction();
};
class PlayLayer {
    unsigned char unknown000[0x13c];
    float flightCenter;
    float flightBottom, flightTop;
    unsigned char unknown148[0x160 - 0x148];
    cocos2d::CCSprite *lowerMask, *upperMask;
    cocos2d::CCSprite *lowerLine, *upperLine;
    unsigned char unknown170[4];
    cocos2d::CCLayer *lowerLayer, *upperLayer;
    unsigned char unknown17c[8];
    bool groundEnabled;
    unsigned char unknown185[0x1ac - 0x185];
    float lowerMaskY, upperMaskY;
    unsigned char unknown1b4[3];
    bool tweeningCameraY;
    unsigned char unknown1b8[0x1ec - 0x1b8];
    PlayerObject *player;
    unsigned char unknown1f0[0x210 - 0x1f0];
    float cameraY;
public:
    void switchToFlyMode(GameObject*,bool);
    void animateInGround(bool);
    void toggleGlitter(bool);
    void cameraMoveY(float,float,float);
};
#endif
