#pragma interface
#ifndef GD10_LEVEL_ABI_H
#define GD10_LEVEL_ABI_H
#include "vslots.h"
// Isolated ARM ABI views for the 1.0 level-loading slice, not engine headers.
namespace std {
template<class Char> class char_traits;
template<class T> class allocator {
public:
    allocator();
    ~allocator();
};
template<class Char, class Traits=char_traits<Char>, class Alloc=allocator<Char> >
class basic_string {
    Char *storage;
public:
    basic_string(const Char *, const Alloc& = Alloc());
    basic_string(const basic_string&);
    ~basic_string();
    basic_string& operator=(const Char*);
    const Char* c_str() const;
    unsigned find(const Char*,unsigned) const;
};
typedef basic_string<char> string;
}

namespace cocos2d {
class CCPoint {
    unsigned char inherited[24];
public:
    float x,y;
    CCPoint();
    CCPoint(float,float);
    CCPoint(const CCPoint&);
    CCPoint& operator=(const CCPoint&);
    ~CCPoint();
};
class CCObject {
public:
    CCObject* autorelease();
    void retain();
};
class CCString : public CCObject {
public:
    static CCString* createWithFormat(const char*,...);
    const char* getCString() const;
    int intValue() const;
    bool boolValue() const;
    float floatValue() const;
};
class CCArray {
public:
    unsigned count();
    CCObject* objectAtIndex(unsigned);
    void addObject(CCObject*);
};
class CCDictionary {
public:
    static CCDictionary* create();
    void setObject(CCObject*,const std::string&);
    CCObject* objectForKey(const std::string&);
    const CCString* valueForKey(const std::string&);
};
struct _ccColor3B { unsigned char r,g,b; };
typedef _ccColor3B ccColor3B;
class CCRect {
    unsigned char prefix[80];
public:
    float width,height;
};
class CCNode {
public:
    CCPoint convertToWorldSpace(const CCPoint&);
    CCPoint convertToNodeSpace(const CCPoint&);
};
class CCSpriteBatchNode : public CCNode {};
class CCSprite : public CCNode {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c)
    virtual void setColor(const ccColor3B&);
    bool isFlipX();
    bool isFlipY();
    const CCRect& getTextureRect();
};
class CCEGLView {
public:
    ROW(0)
    CELL(1,0) CELL(1,1) CELL(1,2)
    virtual float getScreenRight();
};
struct _ccColor4F { float r,g,b,a; };
class CCParticleSystem {
public:
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4) ROW(5) ROW(6) ROW(7)
    CELL(8,0) CELL(8,1) CELL(8,2) CELL(8,3)
    virtual void setStartColor(const _ccColor4F&);
    CELL(8,5) CELL(8,6) CELL(8,7)
    virtual void setEndColor(const _ccColor4F&);
};
class CCParticleSystemQuad : public CCParticleSystem {};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCEGLView* getOpenGLView();
};
}
class AllocatedGameObject : public cocos2d::CCObject {
public:
    virtual void reservedSlot();
    virtual ~AllocatedGameObject();
};
class GameObject;
class RingObject {
public:
    static GameObject* create(const char*);
};
class GameObject : public AllocatedGameObject {
protected:
    unsigned char opaque[0x280-4];
    cocos2d::CCParticleSystemQuad *particleSystem; // +280
    unsigned char gap284[0x2d4-0x284];
    float startX;
    unsigned char gap2d8[0x2f4-0x2d8];
    float spawnX;
    unsigned char tail[0x318-0x2f8];
public:
    CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7) CELL(0,8)
    CELL(0,9) CELL(0,a) CELL(0,b) virtual float getRotation(); virtual void setRotation(float); CELL(0,e)
    CELL(0,f) CELL(1,0) CELL(1,1) virtual const cocos2d::CCPoint& getPosition(); CELL(1,3) CELL(1,4)
    CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8) CELL(1,9) CELL(1,a)
    CELL(1,b) CELL(1,c) virtual void setVisible(bool); CELL(1,e) CELL(1,f) CELL(2,0)
    CELL(2,1) CELL(2,2) CELL(2,3) CELL(2,4) CELL(2,5) CELL(2,6)
    CELL(2,7) CELL(2,8) CELL(2,9) CELL(2,a) CELL(2,b) CELL(2,c)
    CELL(2,d) CELL(2,e) CELL(2,f) CELL(3,0) CELL(3,1) CELL(3,2)
    CELL(3,3) CELL(3,4) CELL(3,5) CELL(3,6) CELL(3,7) CELL(3,8)
    CELL(3,9) CELL(3,a) CELL(3,b) CELL(3,c) CELL(3,d) CELL(3,e)
    CELL(3,f) CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4)
    CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a)
    CELL(4,b) virtual const cocos2d::ccColor3B& getColor(); virtual void setColor(const cocos2d::ccColor3B&); CELL(4,e) CELL(4,f) CELL(5,0)
    CELL(5,1) virtual bool init(); CELL(5,3) virtual void setScale(float); CELL(5,5) CELL(5,6)
    CELL(5,7) CELL(5,8) CELL(5,9) CELL(5,a) CELL(5,b) CELL(5,c)
    CELL(5,d) CELL(5,e) CELL(5,f) CELL(6,0) CELL(6,1) CELL(6,2)
    CELL(6,3) CELL(6,4) CELL(6,5) CELL(6,6) CELL(6,7) CELL(6,8)
    CELL(6,9) CELL(6,a) CELL(6,b) CELL(6,c) CELL(6,d) CELL(6,e)
    CELL(6,f) CELL(7,0) CELL(7,1) CELL(7,2) CELL(7,3) CELL(7,4)
    virtual void setStartPos(cocos2d::CCPoint); CELL(7,6) virtual void setFlipX(bool); virtual void setFlipY(bool); virtual void calculateSpawnXPos(); CELL(7,a)
    CELL(7,b) CELL(7,c) CELL(7,d) CELL(7,e) CELL(7,f) CELL(8,0)
    CELL(8,1) CELL(8,2) CELL(8,3) CELL(8,4) CELL(8,5) virtual bool getShouldSpawn() const;
    virtual cocos2d::CCPoint getStartPos() const; virtual std::string getFrame() const; virtual bool getBlendAdditive() const; virtual bool getUsePlayerColor() const; CELL(8,b) CELL(8,c)
    virtual void setStartRotation(float); CELL(8,e) CELL(8,f) CELL(9,0) CELL(9,1) CELL(9,2)
    CELL(9,3) CELL(9,4) CELL(9,5) CELL(9,6) CELL(9,7) CELL(9,8)
    virtual void setTintColor(cocos2d::ccColor3B); CELL(9,a) virtual void setTintDuration(float); virtual int getObjectKey() const; virtual void setObjectKey(int); CELL(9,e)
    CELL(9,f) CELL(a,0) CELL(a,1) CELL(a,2) CELL(a,3) virtual void setObjectZ(int);
    CELL(a,5) virtual void setObjectParent(cocos2d::CCNode*);
    bool init(const char*);
    static GameObject* create(const char*);
    static GameObject* createObject(const char*);
    static GameObject* objectFromString(std::string);
    static const char* keyToFrame(const char*);
    void addGlow();
    void customSetup();
    static cocos2d::CCDictionary* stringSetupToDict(std::string);
    static const char* getBallFrame(int);
};
class LevelSettingsObject : public AllocatedGameObject {
    unsigned char base[0x128-4];
    cocos2d::ccColor3B startBackground, startGround;
    unsigned char reserved[2];
    int audioTrack;
public:
    CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f)
    ROW(1) ROW(2) ROW(3) CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a)

    virtual void setStartBGColor(cocos2d::ccColor3B); // 0x12c
    CELL(4,c)
    virtual void setStartGColor(cocos2d::ccColor3B);  // 0x134
    CELL(4,e)
    virtual void setAudioTrack(int);                // 0x13c
    bool init();
    static LevelSettingsObject* create();
    static LevelSettingsObject* objectFromString(std::string);
};

class GJGameLevel {
    unsigned char fieldsBeforeLevelString[0x134];
    std::string levelString;
public:
    std::string getLevelString() const;
};
// Slot/layout views used only by the isolated scene fixture.
class PlayerObject : public GameObject {};
class EndPortalObject : public GameObject {
    cocos2d::CCSprite *portalSprite; // +318
public:
    virtual bool init();
    virtual void calculateSpawnXPos();
    static EndPortalObject* create();
    void updateColors(cocos2d::ccColor3B);
};
class AudioEffectsLayer {
public:
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4) ROW(5)
    CELL(6,0) CELL(6,1) CELL(6,2)
    virtual void setRainActive(bool);
};
class PlayLayer : public AllocatedGameObject {
    unsigned char prefix[0x148-4];
    LevelSettingsObject *levelSettings;         // +148
    EndPortalObject *endPortal;                 // +14c
    unsigned char gap150[0x194-0x150];
    cocos2d::CCArray *spawnTriggers;      // +194
    unsigned char gap198[4];
    cocos2d::CCArray *allLevelObjects;           // +19c
    unsigned char gap1a0[8];
    AudioEffectsLayer *audioEffects;            // +1a8
    unsigned char gap1ac[0x1c4-0x1ac];
    int rodBallStyle;                            // +1c4
    unsigned char gap1c8[4];
    float endPortalX;                            // +1cc
    float furthestObjectX;                       // +1d0
    unsigned char gap1d4[0x1ec-0x1d4];
    PlayerObject *player;                       // +1ec
    GJGameLevel *level;                          // +1f0
    unsigned char gap1f4[0x214-0x1f4];
    bool hasStartMarker;                        // +214
    unsigned char gap215[3];
    cocos2d::CCNode *normalBatch;                // +218
    cocos2d::CCSpriteBatchNode *additiveBatch;              // +21c
    unsigned char gap220[8];
    cocos2d::CCPoint startMarker;                 // +228
    unsigned char tail[0x254-0x248];
public:
    static PlayLayer* create(GJGameLevel*);
    bool init(GJGameLevel*);
    void createObjectsFromSetup(std::string);
    void addToSection(GameObject*);
    void toggleAudioRain(bool);
};
#endif
