#include "camera_abi.h"

using namespace cocos2d;
extern "C" long gd10_init_random();

void PlayLayer::updateCamera(float) {
    CCSize win=CCDirector::sharedDirector()->getWinSize();
    float xOffset=win.width/-2.0f+75.0f;
    CCPoint target=cameraPosition;
    float goalY=target.y;
    CCPoint playerPosition=player->getPosition();
    float smoothing=10.0f;
    if (!player->getFlyMode()) {
        float upperMargin=90.0f;
        float lowerMargin=120.0f;
        if (player->getGravityFlipped()) {
            float old=upperMargin;
            upperMargin=lowerMargin;
            lowerMargin=old;
        }
        if (player->getPosition().y>target.y+win.height-upperMargin)
            goalY=playerPosition.y-win.height+upperMargin;
        else if (player->getPosition().y<target.y+lowerMargin)
            goalY=playerPosition.y-lowerMargin;

        if (!player->getGravityFlipped() && player->getLastGroundPos().y==105.0f) {
            if (player->getPosition().y<=target.y+win.height-upperMargin)
                goalY=0.0f;
        }
    } else {
        goalY=shipCameraY+win.height/-2.0f>0.0f ? shipCameraY+win.height/-2.0f : 0.0f;
        smoothing=30.0f;
    }
    float diff=goalY-target.y;
    target.y=target.y+diff/smoothing;
    target.y=target.y>0.0f ? target.y : 0.0f;
    target.y=1140.0f-win.height>target.y ? target.y : 1140.0f-win.height;
    target=CCPoint(player->getPosition().x+xOffset,target.y);
    if (clampStartX)
        target.x=target.x>15.0f ? target.x : 15.0f;

    if (!tweeningX || !tweeningY) {
        float endX=endPortalX-win.width+CCDirector::sharedDirector()->getOpenGLView()->getScreenLeft();
        if (endPortalX>0.0f) {
            target.x=target.x<endX ? target.x : endX;
            if (endX-target.x<50.0f)
                moveCameraToPos(CCPoint(endX,endPortal->getPosition().y+win.height/-2.0f));
        }
    }
    if (!tweeningX)
        cameraPosition.x=target.x;
    if (!tweeningY)
        cameraPosition.y=target.y;

    CCPoint drawn=cameraPosition;
    if (shaking) {
        drawn.x=drawn.x+(static_cast<float>(gd10_init_random())/2147483648.0f*2.0f-1.0f)*shakeAmount;
        drawn.y=drawn.y+(static_cast<float>(gd10_init_random())/2147483648.0f*2.0f-1.0f)*shakeAmount;
    }
    gameLayer->getCamera()->setCenterXYZ(drawn.x,drawn.y,0.0f);
    gameLayer->getCamera()->setEyeXYZ(drawn.x,drawn.y,1.0f);

    float horizontalParallax=0.1f;
    float verticalParallax=0.1f;
    CCPoint backgroundPosition((xOffset-drawn.x)*horizontalParallax,-drawn.y*verticalParallax);
    while (backgroundPosition.x<-backgroundWidth)
        backgroundPosition.x+=backgroundWidth;
    background->setPosition(backgroundPosition);

    CCPoint groundPosition(xOffset-drawn.x,90.0f);
    while (groundPosition.x<-groundWidth)
        groundPosition.x+=groundWidth;
    ground->setPosition(groundPosition);
    groundLayer->setPosition(CCPoint(0.0f,-drawn.y));
    glitter->setPosition(CCPoint(drawn.x+win.width/2.0f,drawn.y+win.height/2.0f));
}
