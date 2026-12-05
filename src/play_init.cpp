#include "play_init_abi.h"

using namespace cocos2d;
using CocosDenshion::SimpleAudioEngine;

extern "C" long gd10_init_random();
extern "C" ccColor3B gd10_init_color3(unsigned char,unsigned char,unsigned char);
extern "C" _ccColor4F gd10_init_color4(ccColor3B);
extern "C" double round(double);
extern "C" double ceil(double);
extern "C" { extern const CCPoint gd10_init_zero __attribute__((visibility("hidden"))); }

#define INIT_LITERAL(name,text) \
    static const char name[] __attribute__((section(".gd_init_" #name))) = text
INIT_LITERAL(sheet,"GJ_GameSheet.png");
INIT_LITERAL(glitter_file,"glitterEffect.plist");
INIT_LITERAL(bg,"game_bg_01_001.png");
INIT_LITERAL(ground_file,"groundSquare_001.png");
INIT_LITERAL(mask,"whiteSquare60_001.png");
INIT_LITERAL(line,"floorLine_001.png");
INIT_LITERAL(shadow,"groundSquareShadow_001.png");
INIT_LITERAL(attempt,"Attempt 1");
INIT_LITERAL(font,"bigFont.fnt");
#undef INIT_LITERAL

static const _ccTexParams background_params __attribute__((section(".gd_init_background_params"))) = {9729,9729,10497,10497};
static const _ccTexParams ground_params __attribute__((section(".gd_init_ground_params"))) = {9729,9729,10497,10497};
static const ccColor3B black __attribute__((section(".gd_init_black"))) = {0,0,0};

bool PlayLayer::init(GJGameLevel* gameLevel) {
    if (!CCLayer::init()) return false;

    hasStartMarker=false;
    activeEnterEffect=1;
    startMarker=CCPoint(0,105);
    furthestObjectX=0;
    zeroField=0;
    attempts=0;
    jumps=0;
    audioPaused=false;
    GameManager::sharedState()->setEditMode(false);
    GameManager::sharedState()->setPlayLayer(this);
    GameManager::sharedState()->setWasHigh(false);
    level=gameLevel;
    level->retain();
    CCSize winSize=CCDirector::sharedDirector()->getWinSize();

    gameLayer=CCLayer::create();
    addChild(gameLayer,1);

    checkpoints=CCArray::create();
    checkpoints->retain();
    hazards=CCArray::create();
    hazards->retain();
    activeObjects=CCArray::create();
    activeObjects->retain();
    allLevelObjects=CCArray::create();
    allLevelObjects->retain();
    spawnTriggers=CCArray::create();
    spawnTriggers->retain();
    stateObjects=CCArray::create();
    stateObjects->retain();

    CCTexture2D* sheetTexture=CCTextureCache::sharedTextureCache()->addImage(sheet);
    normalBatch=CCSpriteBatchNode::create(sheetTexture,29);
    gameLayer->addChild(reinterpret_cast<CCNode*>(normalBatch),1);
    additiveBatch=CCSpriteBatchNode::create(sheetTexture,29);
    additiveBatch->setBlendFunc(__extension__ ( (_ccBlendFunc){770,1}));
    gameLayer->addChild(reinterpret_cast<CCNode*>(additiveBatch),0);

    groundLayer=CCLayer::create();
    addChild(groundLayer,3);
    lowerLayer=CCLayer::create();
    addChild(lowerLayer,4);
    upperLayer=CCLayer::create();
    addChild(upperLayer,4);

    rodBallStyle=static_cast<int>(round((static_cast<float>(gd10_init_random()) / 2147483648.0f)*2.0f) + 1.0);
    glitter=CCParticleSystemQuad::create(glitter_file);
    glitter->setPositionType(kCCPositionTypeFree);
    gameLayer->addChild(reinterpret_cast<CCNode*>(glitter),0);
    glitter->setPosVar(CCPoint(
        (CCDirector::sharedDirector()->getOpenGLView()->getScreenScaleFactorW()*480.0f) /
            CCDirector::sharedDirector()->getOpenGLView()->getScreenScaleFactor()/1.8f,
        (CCDirector::sharedDirector()->getOpenGLView()->getScreenScaleFactorH()*320.0f) /
            CCDirector::sharedDirector()->getOpenGLView()->getScreenScaleFactor()/2.0f));
    glitter->stopSystem();

    background=CCSprite::create(bg);
    _ccTexParams bgParams=background_params;
    background->getTexture()->setTexParameters(&bgParams);
    addChild(reinterpret_cast<CCNode*>(background),-1);
    background->setAnchorPoint(CCPoint(0,0));
    background->setScale(CCDirector::sharedDirector()->getOpenGLView()->getScreenScaleFactorMax()/
        CCDirector::sharedDirector()->getOpenGLView()->getScreenScaleFactor());
    background->setBlendFunc(__extension__ ( (_ccBlendFunc){1,0}));
    background->setColor(gd10_init_color3(40,125,255));
    CCRect backgroundRect=background->getTextureRect();
    scaledBackgroundWidth=backgroundRect.width*reinterpret_cast<CCNode*>(background)->getScale();
    backgroundRect.width=backgroundRect.width*2.0f;
    background->setTextureRect(backgroundRect);

    ground=CCSprite::create(ground_file);
    _ccTexParams gParams=ground_params;
    ground->getTexture()->setTexParameters(&gParams);
    groundLayer->addChild(reinterpret_cast<CCNode*>(ground),2);
    ground->setAnchorPoint(CCPoint(0,1));
    ground->setScale(CCDirector::sharedDirector()->getOpenGLView()->getScreenScaleFactorMax()/
        CCDirector::sharedDirector()->getOpenGLView()->getScreenScaleFactor());
    ground->setColor(gd10_init_color3(0,102,255));
    CCRect groundRect=ground->getTextureRect();
    scaledGroundWidth=groundRect.width*reinterpret_cast<CCNode*>(ground)->getScale();
    int groundRepeats=static_cast<int>(ceil(winSize.width/groundRect.width)+1.0);
    groundRect.width=groundRect.width*groundRepeats;
    ground->setTextureRect(groundRect);
    ground->setPosition(CCPoint(0,90));

    lowerMask=CCSprite::createWithSpriteFrameName(mask);
    lowerMask->setAnchorPoint(CCPoint(0,1));
    float maskExtra=2.0f;
    float maskScaleX=(winSize.width+maskExtra)/lowerMask->getTextureRect().width;
    float heightDifference=(winSize.height-320.0f)/2.0f;
    float maskScaleY=(heightDifference+10.0f+maskExtra)/lowerMask->getTextureRect().height;
    lowerMask->setScaleX(maskScaleX);
    lowerMask->setScaleY(maskScaleY);
    lowerMask->setPosition(CCPoint(maskExtra/-2.0f,0));
    lowerMask->setColor(gd10_init_color3(0,102,255));
    lowerLayer->addChild(reinterpret_cast<CCNode*>(lowerMask),5);

    upperMask=CCSprite::createWithSpriteFrameName(mask);
    upperMask->setAnchorPoint(CCPoint(0,0));
    upperMask->setScaleX(maskScaleX);
    upperMask->setScaleY(maskScaleY);
    upperMask->setPosition(CCPoint(maskExtra/-2.0f,0));
    upperMask->setColor(gd10_init_color3(0,102,255));
    upperLayer->addChild(reinterpret_cast<CCNode*>(upperMask),5);

    lowerLine=CCSprite::createWithSpriteFrameName(line);
    lowerLayer->addChild(reinterpret_cast<CCNode*>(lowerLine),6);
    lowerLine->setPosition(CCPoint(winSize.width/2.0f,0));
    lowerLine->setBlendFunc(__extension__ ( (_ccBlendFunc){770,1}));
    upperLine=CCSprite::createWithSpriteFrameName(line);
    upperLayer->addChild(reinterpret_cast<CCNode*>(upperLine),6);
    upperLine->setPosition(CCPoint(winSize.width/2.0f,0));
    upperLine->setBlendFunc(__extension__ ( (_ccBlendFunc){770,1}));
    lowerY=winSize.height/2.0f-160.0f+10.0f;
    upperY=winSize.height/2.0f+160.0f-10.0f;
    lowerLayer->setPosition(CCPoint(0,lowerY));
    upperLayer->setPosition(CCPoint(0,upperY));

    effects=GameEffectsManager::create(this);
    effects->retain();
    ui=UILayer::create();
    addChild(reinterpret_cast<CCNode*>(ui),10);
    player=PlayerObject::create(GameManager::sharedState()->getPlayerFrame(),0);
    player->setColor(GameManager::sharedState()->colorForIdx(GameManager::sharedState()->getPlayerColor()));
    player->setSecondColor(GameManager::sharedState()->colorForIdx(GameManager::sharedState()->getPlayerColor2()));
    normalBatch->addChild(reinterpret_cast<CCNode*>(player),10);
    glitter->setStartColor(gd10_init_color4(player->getColor()));
    glitter->setEndColor(gd10_init_color4(black));

    sections=CCArray::create();
    sections->retain();
    createObjectsFromSetup(level->getLevelString());
    if (!levelSettings) {
        levelSettings=LevelSettingsObject::create();
        levelSettings->retain();
    }
    reinterpret_cast<CCNode*>(player)->setPosition(startMarker);

    CCSprite* groundLine=CCSprite::createWithSpriteFrameName(line);
    groundLayer->addChild(reinterpret_cast<CCNode*>(groundLine),3);
    groundLine->setPosition(CCPoint(winSize.width/2.0f,90));
    groundLine->setBlendFunc(__extension__ ( (_ccBlendFunc){770,1}));

    SimpleAudioEngine::sharedEngine()->stopBackgroundMusic(false);
    SimpleAudioEngine::sharedEngine()->preloadBackgroundMusic(LevelTools::getAudioFileName(level->getAudioTrack()));
    audioEffects=AudioEffectsLayer::create(LevelTools::getAudioString(level->getAudioTrack()));
    background->addChild(reinterpret_cast<CCNode*>(audioEffects),1);

    CCSprite* leftShadow=CCSprite::createWithSpriteFrameName(shadow);
    leftShadow->setAnchorPoint(CCPoint(0,1));
    leftShadow->setPosition(CCPoint(CCDirector::sharedDirector()->getOpenGLView()->getScreenLeft()-1.0f,90));
    groundLayer->addChild(reinterpret_cast<CCNode*>(leftShadow),3);
    CCSprite* rightShadow=CCSprite::createWithSpriteFrameName(shadow);
    rightShadow->setAnchorPoint(CCPoint(1,1));
    rightShadow->setPosition(CCPoint(CCDirector::sharedDirector()->getOpenGLView()->getScreenRight()+1.0f,90));
    groundLayer->addChild(reinterpret_cast<CCNode*>(rightShadow),3);
    rightShadow->setFlipX(true);
    float shadowOpacity=100.0f;
    leftShadow->setOpacity(static_cast<unsigned char>(shadowOpacity));
    rightShadow->setOpacity(static_cast<unsigned char>(shadowOpacity));
    leftShadow->setScaleX(0.7f);
    rightShadow->setScaleX(0.7f);
    leftShadow->setBlendFunc(__extension__ ( (_ccBlendFunc){774,771}));
    rightShadow->setBlendFunc(__extension__ ( (_ccBlendFunc){774,771}));

    attempts=0;
    attemptLabel=CCLabelBMFont::create(attempt,font,-1.0f,kCCTextAlignmentLeft,gd10_init_zero);
    gameLayer->addChild(reinterpret_cast<CCNode*>(attemptLabel),3);
    runAction(reinterpret_cast<CCAction*>(CCSequence::create(CCDelayTime::create(1.0f),
        CCCallFunc::create(this,
            static_cast<void (CCObject::*)()>(&PlayLayer::startGame)),0)));
    updating=true;
    starting=true;
    updateCamera(0);
    updateVisibility();
    reinterpret_cast<CCNode*>(attemptLabel)->setPosition(CCPoint(cameraX+winSize.width/2.0f,cameraY+winSize.height/2.0f+125.0f));

    if (hasStartMarker) player->setVisible(true);
    else player->setVisible(false);
    tintBackground(levelSettings->getStartBGColor(),0);
    tintGround(levelSettings->getStartGColor(),0);
    toggleAudioRain(false);
    toggleGlitter(false);
    animateOutGround(true);
    GameManager::sharedState()->resetMusic();
    return true;
}
