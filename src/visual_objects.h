#ifndef GD10_VISUAL_OBJECTS_ABI_H
#define GD10_VISUAL_OBJECTS_ABI_H
#include "vslots.h"

// Partial verification-only views pinned to the ARM 1.0 layouts.
namespace cocos2d {
class CCPoint {
    unsigned char base[24];
public:
    float x,y;
    CCPoint(float,float);
    CCPoint(const CCPoint&);
    ~CCPoint();
};
class CCSize {
    unsigned char base[24];
public:
    float width,height;
    ~CCSize();
};
class CCRect {
    unsigned char base[80];
public:
    float width,height;
    CCRect(float,float,float,float);
    ~CCRect();
};
class CCObject {};
class CCArray : public CCObject {
public:
    unsigned count();
    CCObject* objectAtIndex(unsigned);
    void removeObject(CCObject*,bool);
    void addObject(CCObject*);
    bool containsObject(CCObject*);
};
class CCSprite : public CCObject {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4)
    CELL(0,5) CELL(0,6) CELL(0,7) CELL(0,8) CELL(0,9)
    CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d)
    virtual float getScaleX();
    virtual void setScaleX(float);
    CELL(1,0)
    virtual void setScaleY(float);
    virtual const CCPoint& getPosition();
    virtual void setPosition(const CCPoint&);
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8)
    CELL(1,9) CELL(1,a) CELL(1,b)
    virtual bool isVisible();
    virtual void setVisible(bool);
    CELL(1,e) CELL(1,f)
    ROW(2)
    ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4)
    CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9)
    CELL(4,a)
    virtual void setOpacity(unsigned char);
    const CCRect& getTextureRect();
};
class CCNode {
public:
    ROW(0) ROW(1) ROW(2)
    CELL(3,0) CELL(3,1) CELL(3,2) CELL(3,3)
    CELL(3,4) CELL(3,5) CELL(3,6) CELL(3,7)
    CELL(3,8) CELL(3,9) CELL(3,a)
    virtual void addChild(CCNode*);
    virtual void addChild(CCNode*,int);
    void removeFromParentAndCleanup(bool);
};
class CCSpriteBatchNode : public CCNode {};
class CCParticleSystem {
public:
    ROW(0)
    CELL(1,0) CELL(1,1) CELL(1,2) CELL(1,3) CELL(1,4)
    CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8) CELL(1,9)
    CELL(1,a) CELL(1,b) CELL(1,c)
    virtual void setVisible(bool);
    void stopSystem();
    void resetSystem();
};
class CCParticleSystemQuad : public CCParticleSystem {};
class CCEGLView {
public:
    ROW(0)
    CELL(1,0) CELL(1,1) CELL(1,2)
    virtual float getScreenRight();
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCSize getWinSize();
    CCEGLView* getOpenGLView();
};
}
class AudioEffectsLayer {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    ROW(5)
    CELL(6,0)
    virtual float getAudioScale() const;
};
class GameObject : public cocos2d::CCSprite {
    unsigned char _004[0x26c-4];
    cocos2d::CCSprite* overlay;
    unsigned char _270;
    bool tracksState;
    unsigned char _272[0x27c-0x272];
    bool active;
    bool hasOverlay;
    unsigned char _27e[2];
    cocos2d::CCParticleSystemQuad* particle;
    unsigned char _284[0x2f0-0x284];
    bool visibilityLatch;
    unsigned char _2f1[0x2f8-0x2f1];
    bool shouldHide;
    unsigned char _2f9[0x310-0x2f9];
    int objectZ;
    cocos2d::CCNode* objectParent;
public:
    CELL(4,c) CELL(4,d) CELL(4,e) CELL(4,f) CELL(5,0)
    CELL(5,1) CELL(5,2) CELL(5,3)
    virtual void setScale(float);
    CELL(5,5) CELL(5,6) CELL(5,7) CELL(5,8) CELL(5,9)
    CELL(5,a) CELL(5,b) CELL(5,c) CELL(5,d) CELL(5,e)
    CELL(5,f)
    ROW(6)
    virtual void activateObject();
    virtual void deactivateObject();
    CELL(7,2) CELL(7,3)
    virtual cocos2d::CCPoint getRealPosition();
    CELL(7,5) CELL(7,6) CELL(7,7) CELL(7,8) CELL(7,9)
    CELL(7,a) CELL(7,b) CELL(7,c) CELL(7,d) CELL(7,e)
    CELL(7,f) CELL(8,0) CELL(8,1) CELL(8,2)
    virtual int getType() const;
    virtual int getSectionIdx() const;
    CELL(8,5) CELL(8,6) CELL(8,7) CELL(8,8) CELL(8,9)
    CELL(8,a) CELL(8,b) CELL(8,c) CELL(8,d)
    virtual float getStartScaleX() const;
    CELL(8,f)
    virtual float getStartScaleY() const;
    CELL(9,1) CELL(9,2) CELL(9,3) CELL(9,4) CELL(9,5)
    virtual int getEnterEffect() const;
    virtual void setEnterEffect(int);
    CELL(9,8) CELL(9,9) CELL(9,a) CELL(9,b) CELL(9,c)
    CELL(9,d)
    virtual bool getDontTransform() const;
    virtual void setVisible(bool);
    virtual void setOpacity(unsigned char);
    virtual void setPosition(const cocos2d::CCPoint&);
    virtual void setScaleX(float);
    virtual void setScaleY(float);
};
class PlayLayer {
    unsigned char _004[0x154-4];
    int activeEnterEffect;
    unsigned char _158[0x188-0x158];
    cocos2d::CCArray *sections;
    unsigned char _18c[0x1a8-0x18c];
    AudioEffectsLayer* audioEffects;
    unsigned char _1ac[0x1bc-0x1ac];
    int previousFirstSection, previousLastSection;
    unsigned char _1c4[0x20c-0x1c4];
    float cameraX,cameraY;
    unsigned char _214[0x21c-0x214];
    cocos2d::CCSpriteBatchNode* additiveBatch;
public:
    void updateVisibility();
    void applyEnterEffect(GameObject*);
    float getRelativeMod(cocos2d::CCPoint,float,float,float);
    void registerStateObject(GameObject*);
    void unregisterStateObject(GameObject*);
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    CELL(5,0)
    CELL(5,1)
    CELL(5,2)
    CELL(5,3)
    CELL(5,4)
    CELL(5,5)
    CELL(5,6)
    CELL(5,7)
    CELL(5,8)
    CELL(5,9)
    CELL(5,a)
    CELL(5,b)
    virtual cocos2d::CCSpriteBatchNode* getBatchNodeAdd() const;
};
class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3)
    CELL(4,4) CELL(4,5) CELL(4,6) CELL(4,7)
    CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b)
    CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;
    static GameManager* sharedState();
};
#endif
