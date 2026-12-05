#include "visual_objects.h"
using namespace cocos2d;
extern "C" float floorf(float);
extern "C" float ceilf(float);
// The reference contains a local CCPoint addition helper.
extern "C" CCPoint gd10_collision_point_add(const CCPoint&,const CCPoint&);

float PlayLayer::getRelativeMod(CCPoint point,float rightRange,float leftRange,float inset) {
    float halfWidth=CCDirector::sharedDirector()->getOpenGLView()->getScreenRight()/2.0f;
    float distance=0.0f;
    float range;
    if (point.x > cameraX+halfWidth) {
        distance=point.x-inset-cameraX-halfWidth;
        range=rightRange;
    } else {
        distance=cameraX+halfWidth-point.x-inset;
        range=leftRange;
    }
    range=range<1.0f ? 1.0f : range;
    float remaining=halfWidth-distance;
    float mod=remaining/range;
    return (mod<1.0f ? mod>0.0f : true) ? (mod<1.0f ? mod : 1.0f) : 0.0f;
}

void PlayLayer::updateVisibility() {
    float audioScale=audioEffects->getAudioScale();
    CCSize window=CCDirector::sharedDirector()->getWinSize();
    float left=cameraX;
    float right=cameraX+window.width;
    float fadeRange=70.0f;
    int first=static_cast<int>(floorf(left/100.0f)-1.0f);
    int last=static_cast<int>(ceilf(right/100.0f)+1.0f);
    CCRect visibleRect(cameraX,cameraY,window.width,window.height);
    for (int i=first; i<=last; ++i) {
        if (i>=0 && static_cast<unsigned>(i)<sections->count()) {
            CCArray* section=static_cast<CCArray*>(sections->objectAtIndex(i));
            for (int j=0; j<section->count(); ++j) {
                GameObject* object=static_cast<GameObject*>(section->objectAtIndex(j));
                object->activateObject();
                if (object->getType()==8 || object->getType()==10) object->setScale(audioScale);
                CCPoint point=object->getRealPosition();
                float inset=0.0f;
                if (object->getType()==7) inset=object->getTextureRect().width*object->getScaleX()*0.4f;
                float opacity=getRelativeMod(point,fadeRange,fadeRange,inset)*255.0f;
                if (!object->getDontTransform()) {
                    object->setOpacity(static_cast<unsigned char>(opacity));
                    applyEnterEffect(object);
                }
            }
        }
    }
    for (int i=previousFirstSection; i<=previousLastSection; ++i) {
        if (i>=0 && static_cast<unsigned>(i)<sections->count()) {
            CCArray* section=static_cast<CCArray*>(sections->objectAtIndex(i));
            for (int j=0; j<section->count(); ++j) {
                GameObject* object=static_cast<GameObject*>(section->objectAtIndex(j));
                object->deactivateObject();
            }
        }
    }
    previousFirstSection=first;
    previousLastSection=last;
}

void PlayLayer::applyEnterEffect(GameObject* object) {
    if (!object->getEnterEffect()) object->setEnterEffect(activeEnterEffect);
    CCPoint point=object->getRealPosition();
    bool resetScale=false;
    bool resetPosition=false;
    float mod=getRelativeMod(point,60.0f,60.0f,0.0f);
    switch (object->getEnterEffect()) {
        case 5:
            object->setPosition(gd10_collision_point_add(point,CCPoint(0.0f,(1.0f-mod)*-100.0f)));
            resetScale=true;
            break;
        case 4:
            object->setPosition(gd10_collision_point_add(point,CCPoint(0.0f,(1.0f-mod)*100.0f)));
            resetScale=true;
            break;
        case 7:
            object->setPosition(gd10_collision_point_add(point,CCPoint((1.0f-mod)*100.0f,0.0f)));
            resetScale=true;
            break;
        case 6:
            object->setPosition(gd10_collision_point_add(point,CCPoint((1.0f-mod)*-100.0f,0.0f)));
            resetScale=true;
            break;
        case 2:
            if (object->getType()!=8) {
                float scale=mod;
                object->setScaleX(object->getStartScaleX()*scale);
                object->setScaleY(object->getStartScaleY()*scale);
            }
            resetPosition=true;
            break;
        case 3:
            if (object->getType()!=8) {
                float scale=mod;
                object->setScaleX(object->getStartScaleX()*(2.0f-scale));
                object->setScaleY(object->getStartScaleY()*(2.0f-scale));
            }
            resetPosition=true;
            break;
        default:
            resetPosition=true;
            resetScale=true;
            break;
    }
    if (resetPosition) object->setPosition(point);
    if (resetScale && object->getType()!=8) {
        object->setScaleX(object->getStartScaleX());
        object->setScaleY(object->getStartScaleY());
    }
    if (mod==1.0f || mod==0.0f) object->setEnterEffect(0);
}

void GameObject::setOpacity(unsigned char opacity) {
    CCSprite::setOpacity(opacity);
    if (overlay) overlay->setOpacity(static_cast<unsigned char>(static_cast<float>(static_cast<int>(opacity))));
}

void GameObject::setVisible(bool visible) {
    visibilityLatch=true;
    if (visible!=isVisible() && particle) {
        particle->setVisible(visible);
        if (!visible) particle->stopSystem();
        else particle->resetSystem();
    }
    CCSprite::setVisible(visible);
    if (overlay) overlay->setVisible(visible);
}

void GameObject::activateObject() {
    visibilityLatch=false;
    if (active) return;
    active=true;
    if (!shouldHide) {
        setVisible(true);
        if (tracksState) GameManager::sharedState()->getPlayLayer()->registerStateObject(this);
        if (objectParent) objectParent->addChild(reinterpret_cast<CCNode*>(this),objectZ);
        if (hasOverlay)
            GameManager::sharedState()->getPlayLayer()->getBatchNodeAdd()->addChild(reinterpret_cast<CCNode*>(overlay));
    }
}

void GameObject::deactivateObject() {
    if (visibilityLatch) {
        if (!active) return;
        active=false;
        setVisible(false);
        GameManager::sharedState()->getPlayLayer()->unregisterStateObject(this);
        reinterpret_cast<CCNode*>(this)->removeFromParentAndCleanup(false);
        if (hasOverlay) reinterpret_cast<CCNode*>(overlay)->removeFromParentAndCleanup(false);
    } else {
        visibilityLatch=true;
    }
}
