#include "player_init_abi.h"
using namespace cocos2d;

PlayerObject* PlayerObject::create(int frame, CCLayer* layer) {
    PlayerObject* result = new PlayerObject();
    if (result && result->init(frame,layer)) {
        result->autorelease();
    } else if (result) {
        delete result;
        result = 0;
    }
    return result;
}

static const char primaryFormat[] __attribute__((section(".gd_player_primary_format"))) = "player_%02d_001.png";
static const char secondaryFormat[] __attribute__((section(".gd_player_secondary_format"))) = "player_%02d_2_001.png";
static const char shipFrame[] __attribute__((section(".gd_player_ship_frame"))) = "ship_01_001.png";
static const char dragEffect[] __attribute__((section(".gd_player_drag_effect"))) = "dragEffect.plist";
static const char shipDragEffect[] __attribute__((section(".gd_player_ship_drag_effect"))) = "shipDragEffect.plist";
static const char landEffect[] __attribute__((section(".gd_player_land_effect"))) = "landEffect.plist";
static const char streakTexture[] __attribute__((section(".gd_player_streak"))) = "streak.png";
static const ccColor3B streakWhite __attribute__((section(".gd_player_streak_white"))) = {255,255,255};
extern const CCRect gd10_player_rect_zero __attribute__((visibility("hidden")));
extern const CCPoint gd10_player_point_zero __attribute__((visibility("hidden")));
extern "C" ccColor3B gd10_color3(unsigned char,unsigned char,unsigned char);
extern "C" _ccColor4F gd10_death_color4(ccColor3B);

bool PlayerObject::init(int frame, CCLayer* layer) {
    frame=frame>0 ? (frame<=13 ? frame : 13) : 1;
    const char* primary=CCString::createWithFormat(primaryFormat,frame)->getCString();
    const char* secondary=CCString::createWithFormat(secondaryFormat,frame)->getCString();
    if (!GameObject::init(primary)) return false;
    pointer_31c=0;
    if (layer) {
        effectsLayer=layer;
        countsJumps=false;
    } else {
        effectsLayer=GameManager::sharedState()->getPlayLayer()->getGameLayer();
        countsJumps=true;
    }
    setTextureRect(gd10_player_rect_zero);
    primaryIcon=CCSprite::createWithSpriteFrameName(primary);
    addChild(primaryIcon,1);
    secondaryIcon=CCSprite::createWithSpriteFrameName(secondary);
    primaryIcon->addChild(secondaryIcon,-1);
    secondaryIcon->setPosition(primaryIcon->convertToNodeSpace(gd10_player_point_zero));
    shipIcon=CCSprite::createWithSpriteFrameName(shipFrame);
    addChild(shipIcon,2);
    shipIcon->setVisible(false);
    yVelocity=0.0;
    isJumping=false;
    canJump=false;
    onGround=false;
    dead=false;
    xVelocity=5.7700018882751465;
    jumpStart=11.180031776428223;
    gravity=0.9581990242004395;
    state_388=0;
    particle=CCParticleSystemQuad::create(dragEffect);
    particle->setPositionType(kCCPositionTypeFree);
    effectsLayer->addChild(particle,-1);
    particle->stopSystem();
    particleActive=false;
    shipExhaust=CCParticleSystemQuad::create(dragEffect);
    shipExhaust->setPositionType(kCCPositionTypeFree);
    effectsLayer->addChild(shipExhaust,-1);
    shipExhaust->stopSystem();
    shipExhaust->setPosVar(CCPoint(0.0f,2.0f));
    shipThrust=CCParticleSystemQuad::create(dragEffect);
    shipThrust->setPositionType(kCCPositionTypeFree);
    effectsLayer->addChild(shipThrust,-1);
    shipThrust->stopSystem();
    shipExhaust->setSpeed(shipExhaust->getSpeed()*0.2f);
    shipExhaust->setSpeedVar(shipExhaust->getSpeedVar()*0.2f);
    shipThrust->setPosVar(CCPoint(0.0f,2.0f));
    shipThrust->setSpeed(shipThrust->getSpeed()*2.0f);
    shipThrust->setSpeedVar(shipThrust->getSpeedVar()*2.0f);
    shipThrust->setAngleVar(shipThrust->getAngleVar()*2.0f);
    shipThrust->setStartSize(shipThrust->getStartSize()*1.5f);
    shipThrust->setStartSizeVar(shipThrust->getStartSizeVar()*1.5f);
    thrustParticleActive=false;
    shipExhaust->setStartColor(gd10_death_color4(gd10_color3(255,100,0)));
    shipExhaust->setEndColor(gd10_death_color4(gd10_color3(255,0,0)));
    shipThrust->setStartColor(gd10_death_color4(gd10_color3(255,190,0)));
    shipThrust->setEndColor(gd10_death_color4(gd10_color3(255,0,0)));
    trailParticle=CCParticleSystemQuad::create(shipDragEffect);
    trailParticle->setPositionType(kCCPositionTypeGrouped);
    effectsLayer->addChild(trailParticle,1);
    trailParticle->stopSystem();
    groundBurstA=CCParticleSystemQuad::create(landEffect);
    groundBurstA->setPositionType(kCCPositionTypeGrouped);
    effectsLayer->addChild(groundBurstA,1);
    groundBurstA->stopSystem();
    groundBurstB=CCParticleSystemQuad::create(landEffect);
    groundBurstB->setPositionType(kCCPositionTypeGrouped);
    effectsLayer->addChild(groundBurstB,1);
    groundBurstB->stopSystem();
    streak=CCMotionStreak::create(0.3f,3.0f,10.0f,streakWhite,streakTexture);
    effectsLayer->addChild(streak,0);
    streak->setBlendFunc((_ccBlendFunc){0x302,1});
    deactivateStreak();
    return true;
}
