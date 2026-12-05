#include "level_abi.h"

// Exact-address dependencies for the two old GNU string helpers. The
// original split routine is the PlayLayer translation unit's copy.
extern "C" cocos2d::CCArray* gd10_split_scene_records(const char*,const char*);
extern "C" bool gd10_scene_string_equal(const std::string&,const std::string&);

#define SCENE_LITERAL(name, text) \
    static const char name[] __attribute__((section(".gd_scene_" #name))) = text
SCENE_LITERAL(space," ");
SCENE_LITERAL(empty,"");
SCENE_LITERAL(separator,";");
SCENE_LITERAL(rodPrefix,"rod_0");
SCENE_LITERAL(portalPrefix,"portal_0");
SCENE_LITERAL(front1,"portal_01_front_001.png");
SCENE_LITERAL(back1,"portal_01_back_001.png");
SCENE_LITERAL(front2,"portal_02_front_001.png");
SCENE_LITERAL(back2,"portal_02_back_001.png");
SCENE_LITERAL(front3,"portal_03_front_001.png");
SCENE_LITERAL(back3,"portal_03_back_001.png");
SCENE_LITERAL(back4,"portal_04_back_001.png");
#undef SCENE_LITERAL

void PlayLayer::createObjectsFromSetup(std::string setup) {
    if (!gd10_scene_string_equal(std::string(setup),std::string(space)) &&
        !gd10_scene_string_equal(std::string(setup),std::string(empty))) {
        cocos2d::CCArray *records=gd10_split_scene_records(setup.c_str(),separator);
        cocos2d::CCString *header=static_cast<cocos2d::CCString*>(records->objectAtIndex(0));
        levelSettings=LevelSettingsObject::objectFromString(header->getCString());
        levelSettings->retain();
        for (int i=1;i<records->count();++i) {
            cocos2d::CCString *line=static_cast<cocos2d::CCString*>(records->objectAtIndex(i));
            GameObject *object=GameObject::objectFromString(line->getCString());
            object->setVisible(false);
            if (object->getStartPos().x>furthestObjectX)
                furthestObjectX=object->getStartPos().x;
            if (object->getBlendAdditive()) {
                if (object->getUsePlayerColor()) reinterpret_cast<cocos2d::CCSprite*>(object)->setColor(player->getColor());
                object->setObjectParent(additiveBatch);
            } else {
                object->setObjectParent(normalBatch);
            }
            addToSection(object);
            allLevelObjects->addObject(object);
            if (object->getShouldSpawn()) {
                spawnTriggers->addObject(object);
                object->calculateSpawnXPos();
            }
            if (object->getFrame().find(rodPrefix,0)!=static_cast<unsigned>(-1)) {
                GameObject *ball=GameObject::create(GameObject::getBallFrame(rodBallStyle));
                reinterpret_cast<cocos2d::CCSprite*>(ball)->setColor(player->getColor());
                ball->setObjectParent(additiveBatch);
                ball->setObjectKey(37);
                ball->customSetup();
                int placeAbove=1;
                if (reinterpret_cast<cocos2d::CCSprite*>(object)->isFlipY()) placeAbove=0;
                cocos2d::CCPoint world=reinterpret_cast<cocos2d::CCSprite*>(object)->convertToWorldSpace(
                    cocos2d::CCPoint(reinterpret_cast<cocos2d::CCSprite*>(object)->getTextureRect().width/2.0f,
                    reinterpret_cast<cocos2d::CCSprite*>(object)->getTextureRect().height*placeAbove+placeAbove*10.0f));
                ball->setStartPos(additiveBatch->convertToNodeSpace(world));
                ball->setScale(0.1f);
                addToSection(ball);
                ball->setVisible(false);
            } else if (object->getFrame().find(portalPrefix,0)!=static_cast<unsigned>(-1)) {
                const char *back;
                if (gd10_scene_string_equal(object->getFrame(),std::string(front1))) back=back1;
                else if (gd10_scene_string_equal(object->getFrame(),std::string(front2))) back=back2;
                else if (gd10_scene_string_equal(object->getFrame(),std::string(front3))) back=back3;
                else back=back4;
                GameObject *companion=GameObject::create(back);
                companion->setObjectKey(38);
                companion->customSetup();
                companion->setStartPos(object->getPosition());
                companion->setObjectParent(normalBatch);
                companion->setObjectZ(-1);
                companion->setFlipX(reinterpret_cast<cocos2d::CCSprite*>(object)->isFlipX());
                companion->setFlipY(reinterpret_cast<cocos2d::CCSprite*>(object)->isFlipY());
                companion->setRotation(object->getRotation());
                companion->setStartRotation(object->getRotation());
                addToSection(companion);
            } else {
                switch (object->getObjectKey()) {
                case 31:
                
                if (object->getPosition().x>startMarker.x) {
                    startMarker=object->getPosition();
                    hasStartMarker=true;
                }
                }
            }
        }
    }

    endPortalX=cocos2d::CCDirector::sharedDirector()->getOpenGLView()->getScreenRight()+300.0f
        <furthestObjectX+340.0f
        ?furthestObjectX+340.0f
        :cocos2d::CCDirector::sharedDirector()->getOpenGLView()->getScreenRight()+300.0f;
    endPortal=EndPortalObject::create();
    endPortal->setStartPos(cocos2d::CCPoint(endPortalX,225.0f));
    endPortal->setObjectParent(normalBatch);
    endPortal->setObjectZ(11);
    addToSection(endPortal);
    endPortal->updateColors(player->getColor());
    endPortal->setVisible(false);
    spawnTriggers->addObject(endPortal);
    endPortal->calculateSpawnXPos();
}


EndPortalObject* EndPortalObject::create() {
    EndPortalObject *result=new EndPortalObject();
    if (result && result->init()) {
        result->autorelease();
    } else if (result) {
        delete result;
        result=0;
    }
    return result;
}

void EndPortalObject::calculateSpawnXPos() { spawnX=startX-300.0f; }

void PlayLayer::toggleAudioRain(bool active) { audioEffects->setRainActive(active); }

class GameManager {
    unsigned char membersBeforeMusic[0x140];
    std::string currentMusic;
public:
    void resetMusic();
};
static const char noMusic[] __attribute__((section(".gd_scene_noMusic"))) = "";
void GameManager::resetMusic() { currentMusic=noMusic; }


extern "C" cocos2d::_ccColor4F gd10_portal_float_color(cocos2d::ccColor3B);
void EndPortalObject::updateColors(cocos2d::ccColor3B color) {
    particleSystem->setStartColor(gd10_portal_float_color(color));
    particleSystem->setEndColor(gd10_portal_float_color(color));
    portalSprite->setColor(color);
}
