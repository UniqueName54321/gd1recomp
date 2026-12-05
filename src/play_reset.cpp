#include "play_reset_abi.h"

using namespace cocos2d;
using CocosDenshion::SimpleAudioEngine;

extern "C" void qsort(void*,unsigned,unsigned,int (*)(const void*,const void*));
static const char attemptStat[] __attribute__((section(".gd_reset_attempt_stat"))) = "2";
static const char attemptFormat[] __attribute__((section(".gd_reset_attempt_format"))) = "Attempt %i";
static const char practiceTrack[] __attribute__((section(".gd_reset_practice_track"))) = "StayInsideMe.mp3";

int xComp(const void* a,const void* b) {
    GameObject* first=*static_cast<GameObject* const*>(a);
    GameObject* second=*static_cast<GameObject* const*>(b);
    int firstX=static_cast<int>(first->getSpawnXPos());
    int secondX=static_cast<int>(second->getSpawnXPos());
    return firstX-secondX;
}

void PlayLayer::fullReset() {
    CCSize winSize=CCDirector::sharedDirector()->getWinSize();
    elapsed=0;
    attempts=0;
    jumps=0;
    started=true;
    if (practiceMode) togglePracticeMode(false);
    else resetLevel();
    reinterpret_cast<CCNode*>(attemptLabel)->setPosition(
        CCPoint(cameraX+winSize.width/2.0f,cameraY+winSize.height/2.0f+125.0f));
}

void PlayLayer::resetLevel() {
    audioPaused=false;
    ui->enableMenu();
    stopCameraShake();
    activeEnterEffect=1;
    reinterpret_cast<CCNode*>(this)->stopActionByTag(0);
    reinterpret_cast<CCNode*>(this)->stopActionByTag(1);
    tweeningX=false;
    tweeningY=false;
    toggleGlitter(false);
    canMove=started;
    freezeMovement=false;

    for (int i=0;i<allLevelObjects->count();++i) {
        GameObject* object=reinterpret_cast<GameObject*>(allLevelObjects->objectAtIndex(i));
        object->resetObject();
        object->setEnterEffect(1);
    }
    audioEffects->resetAudioVars();
    player->resetObject();
    animateOutGround(true);
    if (spawnObjects) {
        spawnObjects->release();
        spawnObjects=0;
    }
    spawnObjects=CCArray::create();
    spawnObjects->retain();
    for (int i=0;i<spawnTriggers->count();++i) {
        CCObject* trigger=spawnTriggers->objectAtIndex(i);
        spawnObjects->addObject(trigger);
    }
    qsort(spawnObjects->data->arr,spawnObjects->data->num,sizeof(CCObject*),xComp);

    CCSize winSize=CCDirector::sharedDirector()->getWinSize();
    cameraY=player->getPosition().y-winSize.height+90.0f;
    updateCamera(0.0f);
    updateVisibility();
    started=false;
    tintBackground(settings->getStartBGColor(),0.0f);
    tintGround(settings->getStartGColor(),0.0f);
    loadLastCheckpoint();
    updateCamera(0.0f);
    updateVisibility();
    updateAttempts();
    GameStatsManager::sharedState()->incrementStat(attemptStat);
    level->setAttempts(level->getAttempts()+1);
    if (!practiceMode || hasStartMarker) {
        if (player->getPosition().x>0.0f) {
            if (!SimpleAudioEngine::sharedEngine()->isBackgroundMusicPlaying())
                SimpleAudioEngine::sharedEngine()->playBackgroundMusic(LevelTools::getAudioFileName(level->getAudioTrack()),false);
            float time=player->getPosition().x/311.580108642578125f;
            SimpleAudioEngine::sharedEngine()->setBackgroundMusicTime(time);
            SimpleAudioEngine::sharedEngine()->resumeBackgroundMusic();
        } else if (!SimpleAudioEngine::sharedEngine()->isBackgroundMusicPlaying()) {
            SimpleAudioEngine::sharedEngine()->playBackgroundMusic(LevelTools::getAudioFileName(level->getAudioTrack()),false);
        } else {
            SimpleAudioEngine::sharedEngine()->rewindBackgroundMusic();
        }
    }
}

void PlayLayer::updateAttempts() {
    ++attempts;
    const char* text=CCString::createWithFormat(attemptFormat,attempts)->getCString();
    attemptLabel->setString(text);
    CCSize winSize=CCDirector::sharedDirector()->getWinSize();
    if (attempts!=1)
        reinterpret_cast<CCNode*>(attemptLabel)->setPosition(
            CCPoint(cameraX+winSize.width/2.0f+50.0f,cameraY+winSize.height/2.0f+125.0f));
}

void PlayLayer::togglePracticeMode(bool enabled) {
    if (enabled==practiceMode) return;
    practiceMode=enabled;
    ui->toggleCheckpointsMenu(enabled);
    if (!enabled) {
        while (checkpoints->count()) removeLastCheckpoint();
        SimpleAudioEngine::sharedEngine()->playBackgroundMusic(LevelTools::getAudioFileName(level->getAudioTrack()),false);
        started=true;
        resetLevel();
    } else if (!hasStartMarker) {
        SimpleAudioEngine::sharedEngine()->pauseBackgroundMusic();
        SimpleAudioEngine::sharedEngine()->playBackgroundMusic(practiceTrack,true);
    }
}
