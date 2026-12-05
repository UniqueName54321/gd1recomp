#include "end_portal.h"
using namespace cocos2d;

extern "C" float roundf(float);
extern "C" float sqrtf(float);
extern "C" CCPoint gd10_end_point_add(const CCPoint&,const CCPoint&);
extern "C" CCPoint gd10_collision_point_add(const CCPoint&,const CCPoint&);
extern const CCRect gd10_end_empty_rect __attribute__((visibility("hidden")));

static const char portalFrame[] __attribute__((section(".gd_end_portal_frame"))) = "edit_eLevelEndBtn_001.png";
static const char portalParticle[] __attribute__((section(".gd_end_portal_particle"))) = "endEffectPortal.plist";
static const char gradientFrame[] __attribute__((section(".gd_end_gradient_frame"))) = "gradientBar.png";
static const char squareFrame[] __attribute__((section(".gd_end_square_frame"))) = "square_02_001.png";
static const char triggerLog[] __attribute__((section(".gd_end_trigger_log"))) = "Play end level effect!";
static const char completionSound[] __attribute__((section(".gd_end_completion_sound"))) = "endStart_02.ogg";

bool EndPortalObject::init() {
    if (!GameObject::init(portalFrame)) return false;
    setTextureRect(gd10_end_empty_rect);
    CCSize window=CCDirector::sharedDirector()->getWinSize();
    shouldSpawn=false;
    field270=false;
    invisible=false;
    dontTransform=true;
    type=7;
    CCParticleSystemQuad* particles=createAndAddParticle(portalParticle,3);
    particles->setPositionType(kCCPositionTypeGrouped);
    particles->setStartRadius(window.height/2.0f);
    particleOffset=CCPoint(-15.0f,0.0f);
    portalSprite=CCSprite::createWithSpriteFrameName(gradientFrame);
    GameManager::sharedState()->getPlayLayer()->getBatchNodeAdd()->addChild(reinterpret_cast<CCNode*>(portalSprite));
    portalSprite->setBlendFunc((_ccBlendFunc){0x302,1});
    portalSprite->setScaleY(window.height*1.5f/portalSprite->getTextureRect().height);
    int count=static_cast<int>(roundf(window.height*1.5f/30.0f));
    for (int i=0; i<count; ++i) {
        CCSprite* square=CCSprite::createWithSpriteFrameName(squareFrame);
        addChild(reinterpret_cast<CCNode*>(square));
        square->setRotation(-90.0f);
        square->setPosition(CCPoint(0.0f,(count/2)*30.0f + i*-30.0f));
    }
    return this;
}

void EndPortalObject::setPosition(const CCPoint& point) {
    GameObject::setPosition(point);
    if (portalSprite) portalSprite->setPosition(gd10_end_point_add(point,CCPoint(-29.0f,0.0f)));
    if (particleSystem) particleSystem->setPosition(gd10_end_point_add(getPosition(),particleOffset));
}

void EndPortalObject::setVisible(bool visible) {
    bool wasVisible=isVisible();
    GameObject::setVisible(visible);
    if (visible && !wasVisible) {
        CCSize window=CCDirector::sharedDirector()->getWinSize();
        float y;
        if (GameManager::sharedState()->getPlayLayer()->getPlayer()->getFlyMode()) {
            y=GameManager::sharedState()->getPlayLayer()->getCameraPos().y+window.height/2.0f;
        } else {
            y=GameManager::sharedState()->getPlayLayer()->getCameraPos().y+window.height/2.0f>225.0f
                ? GameManager::sharedState()->getPlayLayer()->getCameraPos().y+window.height/2.0f
                : 225.0f;
        }
        setStartPos(CCPoint(getPosition().x,y));
        particleSystem->update(1.0f);
    }
}

void EndPortalObject::triggerObject() {
    CCLog(triggerLog);
    GameManager::sharedState()->getPlayLayer()->getUILayer()->disableMenu();
    PlayerObject* player=GameManager::sharedState()->getPlayLayer()->getPlayer();
    player->lockPlayer();
    player->toggleGhostEffect(FastGhost);
    CCPoint start=player->getPosition();
    CCPoint target=gd10_end_point_add(getPosition(),CCPoint(50.0f,0.0f));
    float duration=1.0f;
    _ccBezierConfig curve;
    curve.controlPoint1=CCPoint(start.x,start.y);
    curve.controlPoint2=CCPoint(start.x+40.0f,target.y+150.0f);
    curve.endPosition=CCPoint(target.x,target.y-20.0f);
    CCActionInterval* travel=CCBezierTo::create(duration,curve);
    travel=CCEaseIn::create(travel,1.2f);
    CCCallFunc* finish=CCCallFunc::create(GameManager::sharedState()->getPlayLayer(),
        static_cast<void (CCObject::*)()>(&PlayLayer::levelComplete));
    CCSequence* sequence=CCSequence::create(travel,finish,0);
    reinterpret_cast<CCNode*>(player)->runAction(sequence);
    CCActionInterval* rotation=CCRotateBy::create(duration,360.0f);
    rotation=CCEaseIn::create(rotation,1.5f);
    reinterpret_cast<CCNode*>(player)->runAction(rotation);
}

void PlayLayer::showCompleteEffect() {
    GameSoundManager::sharedManager()->playEffect(completionSound,1.0f,0.0f,1.0f);
    float pulses=8.0f;
    float interval=0.195f;
    float offset=30.0f;
    float range=sqrtf(CCDirector::sharedDirector()->getOpenGLView()->getScreenRight()*
                      CCDirector::sharedDirector()->getOpenGLView()->getScreenRight()+
        (CCDirector::sharedDirector()->getOpenGLView()->getScreenTop()/2.0f)*
        (CCDirector::sharedDirector()->getOpenGLView()->getScreenTop()/2.0f));
    CCLightFlash* flash=CCLightFlash::create();
    gameLayer->addChild(flash,0);
    flash->setFlashP(getParent());
    flash->setFlashZ(100);
    flash->playEffect(gd10_collision_point_add(endPortal->getPosition(),CCPoint(offset,0.0f)),player->getColor(),
        1.0f,0.0f,20.0f,10.0f,range+offset+10.0f,0.18f,0.04f,interval,
        0.04f,0.04f,-90.0f,45.0f,155.0f,100.0f,static_cast<int>(pulses),true,false,0.4f);
    shakeCamera((pulses+2.0f)*interval);
    reinterpret_cast<CCNode*>(this)->runAction(CCSequence::create(CCDelayTime::create((pulses+2.0f)*interval),
        CCCallFunc::create(this,
            static_cast<void (CCObject::*)()>(&PlayLayer::showCompleteText)),0));
}

CCParticleSystemQuad* GameObject::createAndAddParticle(const char* file,int z) {
    if (particleSystem) {
        reinterpret_cast<CCObject*>(particleSystem)->release();
        reinterpret_cast<CCNode*>(particleSystem)->removeMeAndCleanup();
        particleSystem=0;
    }
    particleSystem=CCParticleSystemQuad::create(file);
    GameManager::sharedState()->getPlayLayer()->getGameLayer()->addChild(reinterpret_cast<CCNode*>(particleSystem),z);
    reinterpret_cast<CCObject*>(particleSystem)->retain();
    particleSystem->stopSystem();
    return particleSystem;
}

// Translation-unit-local Cocos point addition used by the original portal.
extern "C" CCPoint gd10_end_point_add(const CCPoint& a,const CCPoint& b) {
    return CCPoint(a.x+b.x,a.y+b.y);
}
