// Partial 32-bit layouts for byte matching only. Do not link these fragments
// together with accessors.cpp as if they were complete class declarations.
#include "vslots.h"
namespace cocos2d {
class CCPoint;
class CCObject {
public:
    void release();
};
class CCAction {
public:
    void setTag(int);
};
class CCFiniteTimeAction : public CCAction {};
class CCActionInterval : public CCFiniteTimeAction {};
class CCDelayTime : public CCActionInterval { public: static CCDelayTime* create(float); };
class CCCallFunc : public CCFiniteTimeAction {
public: static CCCallFunc* create(CCObject*,void (CCObject::*)());
};
class CCSequence : public CCActionInterval { public: static CCSequence* create(CCFiniteTimeAction*,...); };
class CCActionTween : public CCActionInterval {
public:
    static CCActionTween* create(float,const char*,float,float);
};
class CCRotateBy : public CCActionInterval {
public:
    static CCRotateBy* create(float,float);
};
class CCEaseInOut : public CCActionInterval {
public:
    static CCEaseInOut* create(CCActionInterval*,float);
};
class CCNode {
public:
    void stopActionByTag(int);
    CCAction* getActionByTag(int);
    CCAction* runAction(CCAction*);
    void scheduleUpdate();
    void removeMeAndCleanup();
    CCPoint convertToWorldSpace(const CCPoint&);
    CCPoint convertToNodeSpace(const CCPoint&);
};
class CCArray {
public:
    static CCArray* create();
    unsigned count();
    CCObject* lastObject();
    bool containsObject(CCObject*);
    void addObject(CCObject*);
    void removeObject(CCObject*,bool);
    CCObject* objectAtIndex(unsigned);
    void removeObjectAtIndex(unsigned,bool);
    void removeLastObject(bool);
    void removeAllObjects();
};
class CCDictionary {
public:
    void removeAllObjects();
};
class CCMotionStreak {
public:
    ROW(0)
    CELL(1,0) CELL(1,1) CELL(1,2)
    virtual void setPosition(const CCPoint&);
    void resumeStroke();
    void stopStroke();
};
class CCPoint;
struct _ccColor3B {unsigned char r,g,b;};
typedef _ccColor3B ccColor3B;
class CCParticleSystem {
public:
    ROW(0)
    CELL(1,0) CELL(1,1)
    virtual const CCPoint& getPosition();
    virtual void setPosition(const CCPoint&);
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7)
    CELL(1,8) CELL(1,9) CELL(1,a) CELL(1,b)
    CELL(1,c) CELL(1,d) CELL(1,e) CELL(1,f)
    CELL(2,0) CELL(2,1) CELL(2,2)
    virtual CCNode* getParent();
    CELL(2,4) CELL(2,5) CELL(2,6) CELL(2,7)
    CELL(2,8) CELL(2,9) CELL(2,a) CELL(2,b)
    CELL(2,c) CELL(2,d) CELL(2,e) CELL(2,f)
    ROW(3) ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4)
    CELL(5,5) CELL(5,6) CELL(5,7) CELL(5,8)
    virtual float getAngle();
    virtual void setAngle(float);
    CELL(5,b) CELL(5,c)
    virtual const CCPoint& getGravity();
    virtual void setGravity(const CCPoint&);
    void stopSystem();
    void resumeSystem();
    void resetSystem();
};
class CCParticleSystemQuad : public CCParticleSystem {};
class CCSprite {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3)
    CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b)
    CELL(0,c) CELL(0,d) CELL(0,e)
    virtual void setScaleX(float);
    CELL(1,0)
    virtual void setScaleY(float);
    CELL(1,2) CELL(1,3) CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7)
    CELL(1,8) CELL(1,9) CELL(1,a) CELL(1,b) CELL(1,c)
    virtual void setVisible(bool);
    CELL(1,e) CELL(1,f)
    ROW(2) ROW(3) ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3)
    virtual void setScale(float);
};
class CCPoint {
    unsigned char inheritedState[0x18];
public:
    float x,y;
    CCPoint(float,float);
    CCPoint(const CCPoint&);
    ~CCPoint();
    CCPoint& operator=(const CCPoint&);
    CCPoint operator+(const CCPoint&) const __asm__("gd10_point_add");
};
class IconPositionSource {
public:
    ROW(0)
    CELL(1,0) CELL(1,1)
    virtual const CCPoint& getPosition();
};
class CCSize {
    unsigned char inheritedState[24];
public:
    float width,height;
    CCSize(float,float);
    ~CCSize();
};
class CCRect {
    unsigned char inheritedState[24];
public:
    CCPoint origin;
    CCSize size;
    CCRect();
    CCRect(float,float,float,float);
    CCRect(const CCRect&);
    ~CCRect();
    static float CCRectGetMinX(const CCRect&);
    static float CCRectGetMinY(const CCRect&);
    static float CCRectGetMaxX(const CCRect&);
    static float CCRectGetMaxY(const CCRect&);
    static float CCRectGetMidX(const CCRect&);
    static float CCRectGetMidY(const CCRect&);
    static bool CCRectIntersectsRect(const CCRect&,const CCRect&);
    static bool CCRectContainsPoint(const CCRect&,const CCPoint&);
    CCRect& operator=(const CCRect&);
};
}
extern "C" float floorf(float);
class GameObject;
class AudioEffectsLayer {
public:
    void audioStep(float);
};
class CheckpointObject {
public:
    GameObject* getObject();
};

enum PlayerButton { Jump=1, PlayerButtonMax=0x7fffffff };
// Empty source-level view models the CCObject base for pointer conversions;
// it does not replace the partial layout below.
class PlayerObject : public cocos2d::CCObject {
    unsigned char unknown_004[0x32c-4];
    cocos2d::IconPositionSource *shipIcon;
    cocos2d::CCMotionStreak* streak;
    unsigned char unknown_334[4];
    double xVelocity, jumpStart, gravity;
    bool noPortalCircle;
    bool isJumping, canJump, buttonHeld;
    unsigned char unknown_354;
    bool jumpVisual, countsJumps, buttonQueued;
    unsigned char unknown_358;
    bool particleActive;
    bool thrustParticleActive;
    unsigned char unknown_35b;
    float temporaryMotion, temporaryMotionStart;
    unsigned char unknown_364[4];
    double yVelocity;
    unsigned char unknown_370[8];
    double snapOffsetX;
    float jumpTime;
    GameObject *lastContact;
    unsigned char unknown_388[4];
    int checkpointStep;
    cocos2d::CCPoint previousPosition;
    cocos2d::CCParticleSystem* particle;
    cocos2d::CCParticleSystemQuad *shipExhaust, *shipThrust;
    cocos2d::CCParticleSystemQuad *trailParticle;
    bool alternateBurst;
    unsigned char unknown_3c1[3];
    cocos2d::CCParticleSystemQuad *groundBurstA, *groundBurstB;
    bool flyMode, gravityFlipped, dead;
    unsigned char unknown_3cf;
    cocos2d::CCPoint lastPosition;
    cocos2d::CCPoint portalPosition;
    unsigned char unknown_410[4];
    bool onGround, locked;
    unsigned char unknown_416[2];
    cocos2d::CCPoint lastGroundPosition;
    GameObject *touchedRing, *portalObject;
    bool hasJumped, hasRingJumped;
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3)
    virtual void update(float);
    CELL(0,5) CELL(0,6) CELL(0,7) CELL(0,8) CELL(0,9)
    CELL(0,a) CELL(0,b)
    virtual float getRotation();
    virtual void setRotation(float);
    CELL(0,e) CELL(0,f)
    CELL(1,0)
    virtual void setScaleY(float);
    virtual const cocos2d::CCPoint& getPosition();
    virtual void setPosition(const cocos2d::CCPoint&);
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7)
    CELL(1,8) CELL(1,9) CELL(1,a) CELL(1,b) CELL(1,c)
    virtual void setVisible(bool);
    CELL(1,e) CELL(1,f)
    ROW(2) ROW(3) ROW(4) ROW(5) ROW(6)
    CELL(7,0) CELL(7,1)
    virtual cocos2d::CCRect getObjectRect();
    virtual cocos2d::CCRect getObjectRect(float,float);
    CELL(7,4) CELL(7,5) CELL(7,6) CELL(7,7)
    CELL(7,8) CELL(7,9) CELL(7,a) CELL(7,b)
    CELL(7,c) CELL(7,d) CELL(7,e) CELL(7,f)
    ROW(8) ROW(9)
    CELL(a,0) CELL(a,1) CELL(a,2) CELL(a,3) CELL(a,4)
    CELL(a,5) CELL(a,6)
    virtual bool getFlyMode() const;
    virtual bool getGravityFlipped() const;
    virtual bool getIsDead() const;
    CELL(a,a)
    virtual void setLastP(cocos2d::CCPoint);
    CELL(a,c)
    virtual void setPortalP(cocos2d::CCPoint);
    CELL(a,e) CELL(a,f)
    CELL(b,0) CELL(b,1) CELL(b,2) CELL(b,3) CELL(b,4)
    virtual void setTouchedRing(GameObject*);
    void updateShipRotation();
    cocos2d::CCPoint getRealPosition();
    void activateStreak();
    void deactivateStreak();
    void deactivateParticle();
    void lockPlayer();
    void releaseButton(PlayerButton);
    void stopRotation();
    int flipMod();
    void runRotateAction();
    void gravityUp();
    void gravityDown();
    void speedUp();
    void speedDown();
    void yStartUp();
    void yStartDown();
    void logValues();
    bool playerIsFalling();
    void updateJump(float);
    void flipGravity(bool);
    void touchedObject(GameObject*);
    void tryPlaceCheckpoint();
    void hitGround(bool);
    void collidedWithObject(float, GameObject*);
    void checkSnapJumpToObject(GameObject*);
    void toggleFlyMode(bool);
    void propellPlayer();
    void ringJump();
    void spawnPortalCircle(cocos2d::ccColor3B,float);
};


cocos2d::CCPoint PlayerObject::getRealPosition() { return getPosition(); }
void PlayerObject::activateStreak() { streak->resumeStroke(); }
void PlayerObject::deactivateStreak() { streak->stopStroke(); }
void PlayerObject::deactivateParticle() {
    if (particleActive) particle->stopSystem();
    particleActive = false;
}
void PlayerObject::lockPlayer() {
    locked = true;
    reinterpret_cast<cocos2d::CCNode*>(this)->stopActionByTag(0);
    releaseButton(Jump);
    deactivateParticle();
    onGround = false;
}

void PlayerObject::runRotateAction() {
    stopRotation();
    cocos2d::CCAction* action=cocos2d::CCRotateBy::create(0.43333333333333335f,flipMod()*180);
    action->setTag(0);
    reinterpret_cast<cocos2d::CCNode*>(this)->runAction(action);
}
bool PlayerObject::playerIsFalling() {
    return !gravityFlipped ? yVelocity < gravity+gravity : yVelocity > gravity+gravity;
}
void PlayerObject::gravityUp() { gravity += 0.00010000000474974513; logValues(); }
void PlayerObject::gravityDown() { gravity -= 0.00010000000474974513; logValues(); }
void PlayerObject::speedUp() { xVelocity += 0.0005f; logValues(); }
void PlayerObject::speedDown() { xVelocity -= 0.0005f; logValues(); }
void PlayerObject::yStartUp() { jumpStart += 0.001f; logValues(); }
void PlayerObject::yStartDown() { jumpStart -= 0.001f; logValues(); }

class PlayLayer {
    unsigned char unknown_004[0x140-4];
    float flightBottom, flightTop;
    unsigned char unknown_148[0x150-0x148];
    cocos2d::CCArray* checkpoints;
    unsigned char unknown_154[0x174-0x154];
    cocos2d::CCSprite* lowerGround;
    cocos2d::CCSprite* upperGround;
    unsigned char unknown_17c[0x188-0x17c];
    cocos2d::CCArray* sections;
    cocos2d::CCArray *hazards;
    cocos2d::CCArray* activeObjects;
    unsigned char unknown_194[0x198-0x194];
    cocos2d::CCArray* spawnObjects;
    unsigned char unknown_19c[0x1a0-0x19c];
    cocos2d::CCArray* stateObjects;
    cocos2d::CCParticleSystem* glitter;
    AudioEffectsLayer *audio;
    unsigned char unknown_1ac[0x1b4-0x1ac];
    bool freezeMovement;
    unsigned char unknown_1b5[1];
    bool tweeningCameraX, tweeningCameraY;
    unsigned char unknown_1b8[0x1e0-0x1b8];
    bool audioPaused;
    unsigned char unknown_1e1[0x1ec-0x1e1];
    PlayerObject *player;
    unsigned char unknown_1f0[0x20c-0x1f0];
    float cameraX,cameraY;
    unsigned char unknown_214[0x227-0x214];
    bool started;
    unsigned char unknown_228[0x250-0x228];
    float elapsed;
public:
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3)
    CELL(5,4) CELL(5,5) CELL(5,6) CELL(5,7)
    CELL(5,8) CELL(5,9) CELL(5,a) CELL(5,b)
    CELL(5,c) CELL(5,d)
    virtual cocos2d::_ccColor3B getActiveBGColor() const;
    CELL(5,f)
    CELL(6,0) CELL(6,1) CELL(6,2) CELL(6,3)
    virtual int getJumps() const;
    virtual void setJumps(int);
    void cameraMoveX(float,float,float);
    void cameraMoveY(float,float,float);
    void moveCameraToPos(cocos2d::CCPoint);
    int sectionForPos(cocos2d::CCPoint);
    CheckpointObject* getLastCheckpoint();
    void registerActiveObject(GameObject*);
    void unregisterActiveObject(GameObject*);
    void registerStateObject(GameObject*);
    void unregisterStateObject(GameObject*);
    void addToSection(GameObject*);
    void reorderObjectSection(GameObject*);
    void storeCheckpoint(CheckpointObject*);
    void toggleGlitter(bool);
    void animateOutGroundFinished();
    void checkSpawnObjects();
    void removeObjectFromSection(GameObject*);
    void removeLastCheckpoint();
    void markCheckpoint();
    CheckpointObject* createCheckpoint();
    void startGame();
    void resetLevel();
    void update(float);
    void updateCamera(float);
    void updateVisibility();
    void checkCollisions(float);
    void destroyPlayer();
    void playGravityEffect(bool);
    void animateOutGround(bool);
    void switchToFlyMode(GameObject*,bool);
};
void PlayLayer::cameraMoveX(float target,float duration,float ease) {
    reinterpret_cast<cocos2d::CCNode*>(this)->stopActionByTag(0);
    tweeningCameraX = true;
    cocos2d::CCActionInterval* action=cocos2d::CCActionTween::create(duration,"cTX",cameraX,target);
    action=cocos2d::CCEaseInOut::create(action,ease);
    action->setTag(0);
    reinterpret_cast<cocos2d::CCNode*>(this)->runAction(action);
}
void PlayLayer::cameraMoveY(float target,float duration,float ease) {
    reinterpret_cast<cocos2d::CCNode*>(this)->stopActionByTag(1);
    tweeningCameraY = true;
    cocos2d::CCActionInterval* action=cocos2d::CCActionTween::create(duration,"cTY",cameraY,target);
    action=cocos2d::CCEaseInOut::create(action,ease);
    action->setTag(1);
    reinterpret_cast<cocos2d::CCNode*>(this)->runAction(action);
}
void PlayLayer::storeCheckpoint(CheckpointObject *checkpoint) {
    checkpoints->addObject(reinterpret_cast<cocos2d::CCObject*>(checkpoint));
    GameObject *object=checkpoint->getObject();
    addToSection(object);
}
void PlayLayer::animateOutGroundFinished() {
    lowerGround->setVisible(false);
    upperGround->setVisible(false);
}
void PlayLayer::toggleGlitter(bool enabled) {
    if (enabled) glitter->resumeSystem();
    else glitter->stopSystem();
}

void PlayLayer::moveCameraToPos(cocos2d::CCPoint point) {
    float duration=1.2f;
    cameraMoveX(point.x,duration,1.8f);
    cameraMoveY(point.y,duration,1.8f);
}
int PlayLayer::sectionForPos(cocos2d::CCPoint point) {
    return static_cast<int>(floorf(point.x / 100.0f));
}
CheckpointObject* PlayLayer::getLastCheckpoint() {
    if (checkpoints->count() > 0)
        return reinterpret_cast<CheckpointObject*>(checkpoints->lastObject());
    return 0;
}
void PlayLayer::registerActiveObject(GameObject *object) {
    if (!activeObjects->containsObject(reinterpret_cast<cocos2d::CCObject*>(object)))
        activeObjects->addObject(reinterpret_cast<cocos2d::CCObject*>(object));
}
void PlayLayer::unregisterActiveObject(GameObject *object) {
    activeObjects->removeObject(reinterpret_cast<cocos2d::CCObject*>(object),true);
}
void PlayLayer::registerStateObject(GameObject *object) {
    if (!stateObjects->containsObject(reinterpret_cast<cocos2d::CCObject*>(object)))
        stateObjects->addObject(reinterpret_cast<cocos2d::CCObject*>(object));
}
void PlayLayer::unregisterStateObject(GameObject *object) {
    stateObjects->removeObject(reinterpret_cast<cocos2d::CCObject*>(object),true);
}

class LevelEditorLayer {
public:
    int sectionForPos(cocos2d::CCPoint);
};
int LevelEditorLayer::sectionForPos(cocos2d::CCPoint point) {
    return static_cast<int>(floorf(point.x / 100.0f));
}

class GameLevelManager {
    unsigned char unknown_000[0x130];
    cocos2d::CCDictionary* timestamps;
public:
    void resetAllTimers();
};
void GameLevelManager::resetAllTimers() { timestamps->removeAllObjects(); }

class GameObject {
    unsigned char unknown_004[0x26c-4];
    cocos2d::CCSprite* glow;
    unsigned char unknown_270[4];
    float collisionWidth,collisionHeight;
    unsigned char unknown_27c[0x2a4-0x27c];
    float hitboxX,hitboxY;
    unsigned char unknown_2ac[0x2bc-0x2ac];
    cocos2d::CCPoint originalPosition;
    unsigned char unknown_2dc[0x30e - 0x2dc];
    bool powered;
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3)
    virtual void update(float);
    CELL(0,5) CELL(0,6) CELL(0,7) CELL(0,8) CELL(0,9)
    CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f)
    CELL(1,0) CELL(1,1)
    virtual const cocos2d::CCPoint& getPosition();
    virtual void setPosition(const cocos2d::CCPoint&);
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7)
    CELL(1,8) CELL(1,9) CELL(1,a) CELL(1,b)
    CELL(1,c) CELL(1,d) CELL(1,e) CELL(1,f)
    ROW(2) ROW(3) ROW(4) ROW(5)
    CELL(6,0) CELL(6,1) CELL(6,2) CELL(6,3) CELL(6,4) CELL(6,5) CELL(6,6) CELL(6,7)
    CELL(6,8) CELL(6,9) CELL(6,a) CELL(6,b) CELL(6,c) CELL(6,d) CELL(6,e)
    virtual void triggerObject();
    virtual void activateObject();
    CELL(7,1)
    virtual cocos2d::CCRect getObjectRect();
    virtual cocos2d::CCRect getObjectRect(float,float);
    virtual cocos2d::CCPoint getRealPosition();
    CELL(7,5) CELL(7,6) CELL(7,7)
    CELL(7,8) CELL(7,9)
    virtual void triggerActivated();
    virtual void powerOnObject();
    virtual void powerOffObject();
    CELL(7,d) CELL(7,e) CELL(7,f)
    CELL(8,0)
    virtual int getObjectKey() const;
    CELL(8,2)
    virtual int getType() const;
    virtual int getSectionIdx() const;
    virtual void setSectionIdx(int);
    CELL(8,6) CELL(8,7) CELL(8,8) CELL(8,9) CELL(8,a)
    virtual bool getIsDisabled() const;
    CELL(8,c) CELL(8,d) CELL(8,e) CELL(8,f)
    CELL(9,0) CELL(9,1) CELL(9,2) CELL(9,3)
    virtual float getSpawnXPos() const;
    CELL(9,5) CELL(9,6) CELL(9,7) CELL(9,8) CELL(9,9)
    CELL(9,a) CELL(9,b) CELL(9,c) CELL(9,d) CELL(9,e) CELL(9,f)
    virtual bool getHasBeenActivated() const;
    CELL(a,1)
    virtual void setStateVar(bool);
    void removeGlow();
    void updateState();
    void setStartPos(cocos2d::CCPoint);
    void setScaleX(float);
    void setScaleY(float);
    void setScale(float);
};
cocos2d::CCPoint GameObject::getRealPosition() { return originalPosition; }
cocos2d::CCRect GameObject::getObjectRect() { return getObjectRect(hitboxX,hitboxY); }
void GameObject::updateState() {
    if (powered) return;
    powerOffObject();
}
void GameObject::setStartPos(cocos2d::CCPoint point) {
    originalPosition=point;
    setPosition(point);
}
void GameObject::setScaleX(float value) {
    reinterpret_cast<cocos2d::CCSprite*>(this)->cocos2d::CCSprite::setScaleX(value);
    if (glow) glow->setScaleX(value);
}
void GameObject::setScaleY(float value) {
    reinterpret_cast<cocos2d::CCSprite*>(this)->cocos2d::CCSprite::setScaleY(value);
    if (glow) glow->setScaleY(value);
}
void GameObject::setScale(float value) {
    reinterpret_cast<cocos2d::CCSprite*>(this)->cocos2d::CCSprite::setScale(value);
    if (glow) glow->setScale(value);
}


void PlayLayer::startGame() {
    reinterpret_cast<cocos2d::CCNode*>(this)->scheduleUpdate();
    started=true;
    player->setVisible(true);
    resetLevel();
}
void PlayLayer::removeObjectFromSection(GameObject* object) {
    cocos2d::CCArray *section=reinterpret_cast<cocos2d::CCArray*>(sections->objectAtIndex(object->getSectionIdx()));
    section->removeObject(reinterpret_cast<cocos2d::CCObject*>(object),true);
}
void PlayLayer::markCheckpoint() {
    if (player->getIsDead()) return;
    CheckpointObject *checkpoint=createCheckpoint();
    storeCheckpoint(checkpoint);
    checkpoint->getObject()->activateObject();
}
void PlayLayer::removeLastCheckpoint() {
    if (checkpoints->count() > 0) {
        GameObject *object;
        CheckpointObject *checkpoint;
        checkpoint=reinterpret_cast<CheckpointObject*>(checkpoints->lastObject());
        object=checkpoint->getObject();
        removeObjectFromSection(object);
        object->removeGlow();
        reinterpret_cast<cocos2d::CCNode*>(object)->removeMeAndCleanup();
        checkpoints->removeLastObject(true);
    }
}
void PlayLayer::checkSpawnObjects() {
    GameObject *object;
    bool keepGoing=true;
    while (keepGoing) {
        if (spawnObjects->count() > 0) {
            object=reinterpret_cast<GameObject*>(spawnObjects->objectAtIndex(0));
            if (object->getSpawnXPos() < player->getPosition().x) {
                object->triggerObject();
                spawnObjects->removeObjectAtIndex(0,true);
            } else {
                keepGoing=false;
            }
        } else {
            keepGoing=false;
        }
    }
}

void PlayLayer::addToSection(GameObject *object) {
    cocos2d::CCArray *section;
    int index=sectionForPos(object->getPosition());
    if (sections->count() < static_cast<unsigned>(index+1)) {
        while (sections->count() < static_cast<unsigned>(index+1))
            sections->addObject(reinterpret_cast<cocos2d::CCObject*>(cocos2d::CCArray::create()));
    }
    section=reinterpret_cast<cocos2d::CCArray*>(sections->objectAtIndex(index));
    section->addObject(reinterpret_cast<cocos2d::CCObject*>(object));
    object->setSectionIdx(index);
}
void PlayLayer::reorderObjectSection(GameObject *object) {
    if (sectionForPos(object->getRealPosition()) == object->getSectionIdx()) return;
    removeObjectFromSection(object);
    addToSection(object);
}
void GameObject::removeGlow() {
    if (glow) {
        reinterpret_cast<cocos2d::CCObject*>(glow)->release();
        reinterpret_cast<cocos2d::CCNode*>(glow)->removeMeAndCleanup();
        glow=0;
    }
}

void PlayLayer::update(float dt) {
    GameObject *finishObject;
    unsigned finishIndex;
    int stepIndex;
    GameObject *activeObject;
    unsigned activeIndex;
    GameObject *stateObject;
    unsigned stateIndex;
    float realDt=dt;
    dt *= 60.0f;
    dt = dt > 2.0f ? 2.0f : dt;
    player->setTouchedRing(0);
    // Capture the array index before calling count(), preserving GCC's
    // original evaluation order in the byte-matched loop.
    for (stateIndex=0; ({ register unsigned saved=stateIndex; saved < stateObjects->count(); }); ++stateIndex) {
        stateObject=reinterpret_cast<GameObject*>(stateObjects->objectAtIndex(stateIndex));
        stateObject->setStateVar(false);
    }
    for (activeIndex=0; ({ register unsigned saved=activeIndex; saved < activeObjects->count(); }); ++activeIndex) {
        activeObject=reinterpret_cast<GameObject*>(activeObjects->objectAtIndex(activeIndex));
        activeObject->update(dt);
    }
    player->setLastP(player->getPosition());
    if (!freezeMovement) {
        dt /= 4.0f;
        for (stepIndex=0; stepIndex<4; ++stepIndex) {
            player->update(dt);
            checkCollisions(dt);
            if (freezeMovement) break;
        }
    }
    if (player->getFlyMode()) player->updateShipRotation();
    for (finishIndex=0; ({ register unsigned saved=finishIndex; saved < stateObjects->count(); }); ++finishIndex) {
        finishObject=reinterpret_cast<GameObject*>(stateObjects->objectAtIndex(finishIndex));
        finishObject->updateState();
    }
    updateCamera(dt);
    updateVisibility();
    checkSpawnObjects();
    if (!audioPaused) {
        elapsed += realDt;
        audio->audioStep(realDt);
    }
}

extern "C" float gd10_clock_seconds();
class GameStatsManager {
public:
    static GameStatsManager* sharedState();
    void incrementStat(const char*);
};
class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3)
    CELL(4,4) CELL(4,5) CELL(4,6) CELL(4,7)
    CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;
    static GameManager* sharedState();
};
static const char jumpStat[] __attribute__((section(".gd_jump_stat"), aligned(4))) = "1";

void PlayerObject::updateJump(float dt) {
    float scale, thrust, base;
    if (!flyMode) {
        if (buttonHeld && canJump) {
            isJumping=true;
            onGround=false;
            canJump=false;
            buttonQueued=false;
            yVelocity=jumpStart*flipMod();
            jumpVisual=true;
            runRotateAction();
            jumpTime=gd10_clock_seconds();
            if (countsJumps) {
                GameStatsManager::sharedState()->incrementStat(jumpStat);
                GameManager::sharedState()->getPlayLayer()->setJumps(GameManager::sharedState()->getPlayLayer()->getJumps()+1);
                hasJumped=true;
                return;
            } else return;
        } else if (isJumping) {
            yVelocity-=gravity*dt*flipMod();
            if (playerIsFalling()) {
                isJumping=false;
                unknown_354=true;
                onGround=false;
            } else return;
        } else {
            canJump=false;
            yVelocity-=gravity*dt*flipMod();
            if (!gravityFlipped)
                yVelocity=yVelocity < -15.0 ? -15.0 : yVelocity;
            else
                yVelocity=yVelocity > 15.0 ? 15.0 : yVelocity;
            if (playerIsFalling()) {
                if (!reinterpret_cast<cocos2d::CCNode*>(this)->getActionByTag(0)) runRotateAction();
                bool fast;
                if (!gravityFlipped) fast=yVelocity < -4.0;
                else fast=yVelocity > 4.0;
                if (fast) onGround=false;
                else return;
            } else return;
        }
    } else {
        base=0.8f;
        thrust=base;
        if (buttonHeld) thrust=-1.0f;
        if (!buttonHeld && !playerIsFalling()) thrust=1.2f;
        scale=0.4f;
        if (buttonHeld && playerIsFalling()) scale=0.5f;
        yVelocity-=gravity*dt*flipMod()*thrust*scale;
        if (!gravityFlipped) {
            yVelocity=yVelocity < base * -8.0f ? base * -8.0f : yVelocity;
            yVelocity=yVelocity > 8.0 ? 8.0 : yVelocity;
        } else {
            yVelocity=yVelocity < -8.0 ? -8.0 : yVelocity;
            yVelocity=yVelocity > base * 8.0f ? base * 8.0f : yVelocity;
        }
        if (buttonHeld) onGround=false;
    }
}

extern "C" cocos2d::ccColor3B gd10_color3(unsigned char,unsigned char,unsigned char);
void PlayerObject::flipGravity(bool flipped) {
    if (flipped == gravityFlipped) return;
    gravityFlipped=flipped;
    yVelocity *= 0.5;
    static_cast<cocos2d::CCParticleSystemQuad*>(particle)->setAngle(particle->getAngle()+180.0f);
    static_cast<cocos2d::CCParticleSystemQuad*>(particle)->setGravity(cocos2d::CCPoint(particle->getGravity().x,-particle->getGravity().y));
    groundBurstA->setAngle(groundBurstA->getAngle()+180.0f);
    groundBurstA->setGravity(cocos2d::CCPoint(groundBurstA->getGravity().x,-groundBurstA->getGravity().y));
    groundBurstB->setAngle(groundBurstB->getAngle()+180.0f);
    groundBurstB->setGravity(cocos2d::CCPoint(groundBurstB->getGravity().x,-groundBurstB->getGravity().y));
    if (!noPortalCircle) {
        if (flipped) {
            spawnPortalCircle(gd10_color3(255,200,0),45.0f);
        } else {
            spawnPortalCircle(gd10_color3(0,150,255),45.0f);
        }
    }
    if (flyMode && gravityFlipped) setScaleY(-1.0f);
    else setScaleY(1.0f);
    trailParticle->setAngle(trailParticle->getAngle()+180.0f);
    trailParticle->setGravity(cocos2d::CCPoint(trailParticle->getGravity().x,-trailParticle->getGravity().y));
    activateStreak();
}

float SquareDistance(float,float,float,float);
float Slerp2D(float,float,float);
extern "C" double atan2(double,double);

void PlayerObject::updateShipRotation() {
    float rotationDegrees, blend, oldRadians, angle, dy, dx, threshold;
    cocos2d::CCPoint pos=getPosition();
    threshold=1.2f;
    dx=pos.x-lastPosition.x;
    dy=-(pos.y-lastPosition.y);
    if (SquareDistance(0.0f,0.0f,dx,dy) >= 1.2f) {
        angle=atan2(dy,dx);
        oldRadians=getRotation()*0.01745329238474369f;
        blend=0.15f;
        rotationDegrees=Slerp2D(oldRadians,angle,0.15f)*57.295780181884766f;
        setRotation(rotationDegrees);
    }
}

void PlayerObject::hitGround(bool skipParticle) {
    yVelocity=0.0;
    if (!onGround && !skipParticle) {
        cocos2d::CCParticleSystemQuad *burst;
        if (alternateBurst) burst=reinterpret_cast<cocos2d::CCParticleSystemQuad*>(groundBurstA);
        else burst=reinterpret_cast<cocos2d::CCParticleSystemQuad*>(groundBurstB);
        alternateBurst=!alternateBurst;
        burst->setPosition(getPosition()+cocos2d::CCPoint(0.0f,flipMod()*-15.0f));
        burst->resetSystem();
    }
    onGround=true;
    canJump=true;
    if (reinterpret_cast<cocos2d::CCNode*>(this)->getActionByTag(0)) stopRotation();
    lastGroundPosition=getPosition();
    if (!flyMode) deactivateStreak();
    if (!flyMode) tryPlaceCheckpoint();
    jumpVisual=false;
}

void PlayerObject::update(float dt) {
    dt*=0.9f;
    if (dead) return;
    previousPosition=getPosition();
    if (!locked) updateJump(dt);
    if (!locked) {
        reinterpret_cast<GameObject*>(this)->setPosition(getPosition()+cocos2d::CCPoint(xVelocity*dt,yVelocity*dt));
    }
    cocos2d::CCPoint exhaustWorld=reinterpret_cast<cocos2d::CCNode*>(this)->convertToWorldSpace(
        shipIcon->getPosition()+cocos2d::CCPoint(-12.0f,-4.0f));
    shipExhaust->setPosition(shipExhaust->getParent()->convertToNodeSpace(exhaustWorld));
    shipThrust->setPosition(shipExhaust->getPosition());
    static_cast<cocos2d::CCParticleSystemQuad*>(particle)->setPosition(getPosition()+cocos2d::CCPoint(-10.0f,flipMod()*-13.0f));
    trailParticle->setPosition(getPosition()+cocos2d::CCPoint(1.0f,flipMod()*-15.0f));
    if (flyMode) streak->setPosition(shipExhaust->getPosition());
    else streak->setPosition(getPosition()+cocos2d::CCPoint(-5.0f,0.0f));
    if (!flyMode) {
        if (onGround) {
            if (!particleActive) particle->resumeSystem();
            particleActive=true;
            reinterpret_cast<cocos2d::CCNode*>(this)->stopActionByTag(1);
        } else {
            touchedObject(0);
            if (particleActive) {
                if (reinterpret_cast<cocos2d::CCNode*>(this)->getActionByTag(1)==0) {
                    cocos2d::CCAction *stop=cocos2d::CCSequence::create(cocos2d::CCDelayTime::create(0.06f),
                    cocos2d::CCCallFunc::create(this,
                        static_cast<void (cocos2d::CCObject::*)()>(&PlayerObject::deactivateParticle)),0);
                    stop->setTag(1);
                    reinterpret_cast<cocos2d::CCNode*>(this)->runAction(stop);
                }
            }
        }
    } else {
        if (buttonHeld) {
            if (!thrustParticleActive) shipThrust->resumeSystem();
            thrustParticleActive=true;
        } else {
            if (thrustParticleActive) shipThrust->stopSystem();
            thrustParticleActive=false;
        }
        if (onGround && yVelocity > -1.0) trailParticle->resumeSystem();
        else trailParticle->stopSystem();
    }
    if (flyMode) {
        ++checkpointStep;
        if (checkpointStep > 19) {
            checkpointStep=0;
            tryPlaceCheckpoint();
        }
    }
    if (temporaryMotion != 0.0f) {
        if (gd10_clock_seconds()-temporaryMotionStart > 0.1f)
            temporaryMotion=0.0f;
    }
}

namespace cocos2d {
float CCRect::CCRectGetMinX(const CCRect& r) { return r.origin.x; }
float CCRect::CCRectGetMinY(const CCRect& r) { return r.origin.y; }
float CCRect::CCRectGetMaxX(const CCRect& r) { return r.origin.x+r.size.width; }
float CCRect::CCRectGetMaxY(const CCRect& r) { return r.origin.y+r.size.height; }
bool CCRect::CCRectIntersectsRect(const CCRect& a,const CCRect& b) {
    return !(CCRectGetMaxX(a) < CCRectGetMinX(b)) &&
           !(CCRectGetMaxX(b) < CCRectGetMinX(a)) &&
           !(CCRectGetMaxY(a) < CCRectGetMinY(b)) &&
           !(CCRectGetMaxY(b) < CCRectGetMinY(a));
}
}
cocos2d::CCRect GameObject::getObjectRect(float scaleX,float scaleY) {
    cocos2d::CCSize size(collisionWidth,collisionHeight);
    size.width *= scaleX;
    size.height *= scaleY;
    cocos2d::CCPoint pos=getRealPosition();
    return cocos2d::CCRect(pos.x + size.width / -2.0f,
                           pos.y + size.height / -2.0f,
                           size.width,size.height);
}

bool cocos2d::CCRect::CCRectContainsPoint(const CCRect& r,const CCPoint& p) {
    bool inside=false;
    if (p.x >= CCRectGetMinX(r) && p.x <= CCRectGetMaxX(r) &&
        p.y >= CCRectGetMinY(r) && p.y <= CCRectGetMaxY(r))
        inside=true;
    return inside;
}
extern "C" cocos2d::CCPoint gd10_collision_point_add(const cocos2d::CCPoint&,const cocos2d::CCPoint&);

void PlayerObject::collidedWithObject(float dt, GameObject *object) {
    cocos2d::CCRect playerRect=reinterpret_cast<GameObject*>(this)->getObjectRect();
    cocos2d::CCRect objectRect=object->getObjectRect();
    double margin=flipMod()*10.0f;
    if (flyMode) margin=flipMod()*6.0f;
    double approach=getPosition().y+(playerRect.size.height/-2.0f)*flipMod()+margin;
    double prevApproach=previousPosition.y+(playerRect.size.height/-2.0f)*flipMod()+margin;
    double opposite=getPosition().y+(playerRect.size.height/-2.0f)*-flipMod()-margin;
    double prevOpposite=previousPosition.y+(playerRect.size.height/-2.0f)*-flipMod()-margin;
    double currentEdge, pastEdge;
    double maxY=cocos2d::CCRect::CCRectGetMaxY(objectRect);
    double minY=cocos2d::CCRect::CCRectGetMinY(objectRect);
    bool checkSide=true;
    if (!gravityFlipped || flyMode) {
        if (gravityFlipped) {
            currentEdge=opposite;
            pastEdge=prevOpposite;
        } else {
            currentEdge=approach;
            pastEdge=prevApproach;
        }
        if (currentEdge >= maxY || pastEdge >= maxY) {
            if (yVelocity < 0.0) {
                reinterpret_cast<GameObject*>(this)->setPosition(cocos2d::CCPoint(getPosition().x,playerRect.size.height/2.0f+maxY));
                checkSnapJumpToObject(object);
                hitGround(gravityFlipped && flyMode);
                touchedObject(object);
            }
            checkSide=false;
        }
    }
    if ((gravityFlipped || flyMode) && checkSide) {
        if (!gravityFlipped) {
            currentEdge=opposite;
            pastEdge=prevOpposite;
        } else {
            currentEdge=approach;
            pastEdge=prevApproach;
        }
        if (currentEdge <= minY || pastEdge <= minY) {
            if (yVelocity > 0.0) {
                reinterpret_cast<GameObject*>(this)->setPosition(cocos2d::CCPoint(getPosition().x,playerRect.size.height/-2.0f+minY));
                checkSnapJumpToObject(object);
                hitGround(!gravityFlipped && flyMode);
                touchedObject(object);
            }
            checkSide=false;
        }
    }
    if (checkSide) {
        float narrowed=0.3f;
        cocos2d::CCRect innerRect=reinterpret_cast<GameObject*>(this)->getObjectRect(narrowed,narrowed);
        if (cocos2d::CCRect::CCRectIntersectsRect(innerRect,objectRect))
            GameManager::sharedState()->getPlayLayer()->destroyPlayer();
    }
}


void PlayLayer::checkCollisions(float dt) {
    float floor=105.0f;
    if (player->getPosition().y < floor && !player->getFlyMode()) {
        if (player->getGravityFlipped()) {
            destroyPlayer();
            return;
        }
        reinterpret_cast<GameObject*>(player)->setPosition(cocos2d::CCPoint(player->getPosition().x,floor));
        player->hitGround(false);
    } else if (player->getPosition().y > 1290.0f) {
        destroyPlayer();
        return;
    }
    if (player->getFlyMode()) {
        if (player->getPosition().y > flightTop-15.0f) {
            reinterpret_cast<GameObject*>(player)->setPosition(cocos2d::CCPoint(player->getPosition().x,flightTop-15.0f));
            player->hitGround(!player->getGravityFlipped());
        } else if (player->getPosition().y < flightBottom+15.0f) {
            reinterpret_cast<GameObject*>(player)->setPosition(cocos2d::CCPoint(player->getPosition().x,flightBottom+15.0f));
            player->hitGround(player->getGravityFlipped());
        }
    }
    int section=sectionForPos(player->getPosition());
    for (int i=section-1; i<=section+1; ++i) {
        if (i>=0 && static_cast<unsigned>(i)<sections->count()) {
            cocos2d::CCArray *objects=reinterpret_cast<cocos2d::CCArray*>(sections->objectAtIndex(i));
            for (int j=0;j<objects->count();++j) {
                GameObject *object=reinterpret_cast<GameObject*>(objects->objectAtIndex(j));
                if (object->getType()==2) {
                    hazards->addObject(reinterpret_cast<cocos2d::CCObject*>(object));
                } else if (!object->getIsDisabled()) {
                    cocos2d::CCRect playerRect=player->getObjectRect();
                    cocos2d::CCRect objectRect=object->getObjectRect();
                    if (cocos2d::CCRect::CCRectIntersectsRect(playerRect,objectRect)) {
                        switch (object->getType()) {
                        case 3:
                            if (!player->getGravityFlipped()) playGravityEffect(true);
                            player->setPortalP(object->getPosition());
                            player->flipGravity(true);
                            break;
                        case 4:
                            if (player->getGravityFlipped()) playGravityEffect(false);
                            player->setPortalP(object->getPosition());
                            player->flipGravity(false);
                            break;
                        case 6:
                            player->setPortalP(object->getPosition());
                            player->toggleFlyMode(false);
                            toggleGlitter(false);
                            animateOutGround(false);
                            tweeningCameraY=false;
                            break;
                        case 5:
                            switchToFlyMode(object,false);
                            break;
                        case 9:
                            if (!object->getHasBeenActivated()) {
                                player->setPortalP(gd10_collision_point_add(object->getPosition(),cocos2d::CCPoint(0.0f,-10.0f)));
                                object->triggerActivated();
                                player->propellPlayer();
                            }
                            break;
                        case 10:
                            if (!object->getHasBeenActivated()) {
                                player->setTouchedRing(object);
                                object->powerOnObject();
                                player->ringJump();
                            }
                            break;
                        default:
                            player->collidedWithObject(dt,object);
                            break;
                        }
                    }
                }
            }
        }
    }
    for (int j=0;j<hazards->count();++j) {
        GameObject *object=reinterpret_cast<GameObject*>(hazards->objectAtIndex(j));
        cocos2d::CCRect playerRect=player->getObjectRect();
        cocos2d::CCRect objectRect=object->getObjectRect();
        if (cocos2d::CCRect::CCRectIntersectsRect(playerRect,objectRect)) {
            return destroyPlayer();
        } else {
            goto incrementHazard;
        }
        // Keep the unused break exit in the joined cleanup path, as in
        // the APK. A live hit returns and a miss advances the scan.
        break;
incrementHazard:;
    }
    hazards->removeAllObjects();
    goto collisionPassDone;
collisionPassDone:
    return;
}

float cocos2d::CCRect::CCRectGetMidX(const CCRect& r) { return r.origin.x + r.size.width/2.0; }
float cocos2d::CCRect::CCRectGetMidY(const CCRect& r) { return r.origin.y + r.size.height/2.0; }



void PlayerObject::ringJump() {
    if (touchedRing && buttonQueued && buttonHeld) {
        isJumping=true;
        onGround=false;
        canJump=false;
        buttonQueued=false;
        yVelocity=jumpStart*flipMod();
        runRotateAction();
        portalPosition=touchedRing->getPosition();
        spawnPortalCircle(GameManager::sharedState()->getPlayLayer()->getActiveBGColor(),30.0f);
        touchedRing->triggerActivated();
        touchedRing->powerOffObject();
        touchedRing=0;
        lastGroundPosition=getPosition();
        activateStreak();
        hasRingJumped=true;
    }
}

void PlayerObject::checkSnapJumpToObject(GameObject *object) {
    if (lastContact && lastContact->getObjectKey()!=object->getObjectKey() && lastContact->getType()==0) {
        cocos2d::CCPoint last=lastContact->getPosition();
        cocos2d::CCPoint next=object->getPosition();
        bool snap=false;
        if (next.x==last.x+120.0f && next.y==last.y+flipMod()*30.0f) snap=true;
        else if (next.x==last.x+150.0f && next.y==last.y+flipMod()*-30.0f) snap=true;
        else if (next.x==last.x+90.0f && next.y==last.y+flipMod()*60.0f) snap=true;
        if (snap) {
            float target=object->getPosition().x+snapOffsetX;
            float now=getPosition().x;
            float x;
            if (__builtin_fabsf(target-now)<=1.0f) x=target;
            else if (target>now) x=now+1.0f;
            else x=now-1.0f;
            // GameObject is the position-setter view of the base at offset zero.
            // Preserve the base-pointer evaluation before constructing the point.
            reinterpret_cast<GameObject*>(this)->setPosition(cocos2d::CCPoint(x,getPosition().y));
        }
    }
    lastContact=object;
    snapOffsetX=getPosition().x-object->getPosition().x;
}
