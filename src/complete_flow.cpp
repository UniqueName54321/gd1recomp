#include "complete_flow.h"

using namespace cocos2d;

#define FINISH_TEXT(name, text) \
    static const char name[] __attribute__((section(".gd_finish_" #name))) = text
FINISH_TEXT(win,"YOU WIN!");
FINISH_TEXT(test,"Test mode, not verified!");
FINISH_TEXT(show_end,"Showing End Level Layer!");
FINISH_TEXT(practice_frame,"GJ_practiceComplete_001.png");
FINISH_TEXT(normal_frame,"GJ_levelComplete_001.png");
FINISH_TEXT(particles,"levelComplete01.plist");
#undef FINISH_TEXT

extern "C" long gd10_init_random();
extern "C" _ccColor4F gd10_init_color4(ccColor3B);

void PlayLayer::levelComplete() {
    completionLocked=true;
    CCLog(win);
    if (!hasStartMarker)
        level->setIsVerified(true);
    else
        CCLog(test);

    if (!hasStartMarker) {
        int percent=100;
        level->savePercentage(percent,practiceMode);
        if (level->getLevelType()==1)
            GameManager::sharedState()->reportPercentageForLevel(level->getLevelID(),percent,practiceMode);
        if (!practiceMode && level->getLevelType()!=2)
            GameStatsManager::sharedState()->completedLevel(level->getLevelID(),level->getLevelType()!=1);
    }

    for (int i=0;i<5;++i)
        runAction(CCSequence::create(CCDelayTime::create(i*0.05f),
            CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&PlayLayer::spawnCircle)),0));

    CCCircleWave* wave=CCCircleWave::create(10.0f,250.0f,0.5f,false);
    wave->setLineWidth(4);
    wave->setColor(player->getColor());
    wave->setPosition(endPortal->getPosition());
    gameLayer->addChild(reinterpret_cast<CCNode*>(wave),0);

    if (!practiceMode)
        showCompleteEffect();
    else
        runAction(CCSequence::create(CCDelayTime::create(0.1f),
            CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&PlayLayer::showCompleteText)),0));
}

void PlayLayer::showEndLayer() {
    CCLog(show_end);
    EndLevelLayer* layer=EndLevelLayer::create();
    addChild(reinterpret_cast<CCNode*>(layer),100);
    layer->showLayer(false);
}

void PlayLayer::showCompleteText() {
    CCSize view=CCDirector::sharedDirector()->getWinSize();
    CCPoint center(view.width/2.0f,view.height/2.0f+35.0f);
    const char* frame;
    float scale;
    if (practiceMode) {
        frame=practice_frame;
        scale=1.0f;
    } else {
        frame=normal_frame;
        scale=1.1f;
    }
    CCSprite* banner=CCSprite::createWithSpriteFrameName(frame);
    addChild(banner,15);
    banner->setPosition(center);
    banner->setScale(0.01f);
    float time=1.1f;
    CCActionInterval* grow=CCScaleTo::create(time*0.6f,scale);
    grow=CCEaseElasticOut::create(grow,0.6f);
    CCActionInterval* wait=CCDelayTime::create(time*0.8f);
    CCActionInterval* shrink=CCScaleTo::create(time*0.2f,0.01f,0.01f);
    shrink=CCEaseIn::create(shrink,2.0f);
    CCFiniteTimeAction* hide=CCHide::create();
    CCFiniteTimeAction* remove=CCCallFunc::create(banner,
        static_cast<void (CCObject::*)()>(&CCNode::removeMeAndCleanup));
    CCAction* bannerAction=CCSequence::create(grow,wait,shrink,hide,remove,0);
    banner->runAction(bannerAction);

    CCPoint particlePosition=banner->getPosition();
    CCParticleSystemQuad* colored=CCParticleSystemQuad::create(particles);
    colored->setAutoRemoveOnFinish(true);
    addChild(colored,13);
    colored->setPosition(particlePosition);
    colored->setStartColor(gd10_init_color4(player->getColor()));
    colored->setEndColor(gd10_init_color4(player->getColor()));
    CCParticleSystemQuad* plain=CCParticleSystemQuad::create(particles);
    plain->setAutoRemoveOnFinish(true);
    addChild(plain,13);
    plain->setPosition(colored->getPosition());

    if (!practiceMode) {
        CCCircleWave* portalWave=CCCircleWave::create(10.0f,
            CCDirector::sharedDirector()->getOpenGLView()->getScreenRight(),0.8f,false);
        portalWave->setLineWidth(4);
        portalWave->setColor(player->getColor());
        portalWave->setPosition(endPortal->getPosition());
        gameLayer->addChild(reinterpret_cast<CCNode*>(portalWave),0);
        CCCircleWave* bannerWave=CCCircleWave::create(10.0f,250.0f,0.8f,false);
        bannerWave->setLineWidth(4);
        bannerWave->setColor(player->getColor());
        bannerWave->setPosition(banner->getPosition());
        addChild(reinterpret_cast<CCNode*>(bannerWave),9);

        for (int i=0;i<5;++i)
            runAction(CCSequence::create(CCDelayTime::create(i*0.05f),
                CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&PlayLayer::spawnCircle)),0));
        for (int i=0;i<10;++i)
            runAction(CCSequence::create(CCDelayTime::create(i*0.15f+
                    (static_cast<float>(gd10_init_random())/2147483648.0f*2.0f-1.0f)*0.08f),
                CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&PlayLayer::spawnFirework)),0));
    }
    runAction(CCSequence::create(CCDelayTime::create(1.5f),
        CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&PlayLayer::showEndLayer)),0));
}

static const char firework[] __attribute__((section(".gd_finish_firework"))) = "firework.plist";

void PlayLayer::spawnCircle() {
    CCCircleWave* wave=CCCircleWave::create(10.0f,
        CCDirector::sharedDirector()->getOpenGLView()->getScreenRight(),0.5f,true);
    wave->setLineWidth(4);
    wave->setColor(player->getColor());
    wave->setPosition(endPortal->getPosition());
    gameLayer->addChild(reinterpret_cast<CCNode*>(wave),0);
    wave->setCircleMode(kCircleModeCompletion);
}

void PlayLayer::spawnFirework() {
    ccColor3B waveColor=GameManager::sharedState()->colorForIdx(GameManager::sharedState()->getPlayerColor2());
    _ccColor4F particleColor=gd10_init_color4(
        GameManager::sharedState()->colorForIdx(GameManager::sharedState()->getPlayerColor()));
    CCSize view=CCDirector::sharedDirector()->getWinSize();
    float inset=50.0f;
    CCPoint origin((view.width-inset)*(static_cast<float>(gd10_init_random())/2147483648.0f)+inset,
        (view.height-inset)*(static_cast<float>(gd10_init_random())/2147483648.0f)+inset);
    CCCircleWave* wave=CCCircleWave::create(10.0f,
        static_cast<float>(gd10_init_random())/2147483648.0f*15.0f+35.0f,0.5f,true);
    wave->setLineWidth(4);
    wave->setColor(waveColor);
    wave->setPosition(origin);
    addChild(reinterpret_cast<CCNode*>(wave),10);
    CCParticleSystemQuad* burst=CCParticleSystemQuad::create(firework);
    burst->setAutoRemoveOnFinish(true);
    addChild(burst,13);
    burst->setPosition(origin);
    burst->setStartColor(particleColor);
    burst->setEndColor(particleColor);
}
