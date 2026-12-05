// Translation-unit-local utilities called by PlayLayer::init. This isolated
// view uses the original unsigned RGB bytes and four-float aggregate ABI.
namespace cocos2d {
struct _ccColor3B { unsigned char r,g,b; };
struct _ccColor4F { float r,g,b,a; };
}

extern "C" long lrand48();
extern "C" long gd10_init_random() { return lrand48(); }

extern "C" cocos2d::_ccColor3B gd10_init_color3(unsigned char r,unsigned char g,unsigned char b) {
    cocos2d::_ccColor3B color={r,g,b};
    return color;
}

extern "C" cocos2d::_ccColor4F gd10_init_color4(cocos2d::_ccColor3B rgb) {
    cocos2d::_ccColor4F color={};
    color.a=1.0f;
    color.r=rgb.r/255.0f;
    color.g=rgb.g/255.0f;
    color.b=rgb.b/255.0f;
    return color;
}
