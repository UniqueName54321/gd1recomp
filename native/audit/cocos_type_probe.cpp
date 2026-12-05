// Build only against the actual upstream engine selected by native/engine.
#include <cocos2d.h>
#include <cstdio>
#include <type_traits>

using namespace cocos2d;
static_assert(std::is_same_v<decltype(std::declval<CCSprite&>().getTextureRect()), const CCRect&>);
static_assert(std::is_same_v<decltype(&CCTexture2D::setTexParameters),
                             void(CCTexture2D::*)(cocos2d::ccTexParams*)>);
static_assert(std::is_same_v<decltype(std::declval<CCDirector&>().getWinSize()), CCSize>);

int main() {
    // Force the engine linker to resolve these API entries without running a
    // director, creating an OpenGL context, or invoking any matching object.
    using BatchFactory = CCSpriteBatchNode*(*)(CCTexture2D*,unsigned);
    BatchFactory volatile makeBatch = &CCSpriteBatchNode::createWithTexture;
    auto volatile setParams = &CCTexture2D::setTexParameters;
    if (!makeBatch || !setParams)
        return 1;
    CCRect rect(10.0f,20.0f,30.0f,40.0f);
    CCPoint inside(11.0f,21.0f);
    if (!CCRect::CCRectContainsPoint(rect,inside))
        return 1;
    std::printf("Cocos %s sizes: CCPoint=%zu CCSize=%zu CCRect=%zu CCNode=%zu CCSprite=%zu CCLayer=%zu "
                "CCObject-member-callback=%zu\n", cocos2dVersion(), sizeof(CCPoint), sizeof(CCSize),
                sizeof(CCRect), sizeof(CCNode), sizeof(CCSprite), sizeof(CCLayer),
                sizeof(void(CCObject::*)()));
    return 0;
}
