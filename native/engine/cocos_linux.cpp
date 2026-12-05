#include "cocos_linux.h"
#include <cocos2d.h>
#include <SDL.h>
#include <memory>

namespace {
SDL_Window* window = nullptr;
SDL_GLContext context = nullptr;
bool video = false;

class HostApplication : public cocos2d::CCApplication {
public:
    bool applicationDidFinishLaunching() override { return true; }
    void applicationDidEnterBackground() override {}
    void applicationWillEnterForeground() override {}
};
std::unique_ptr<HostApplication> app;
cocos2d::CCEGLView* view = nullptr;

void release_window() {
    if (context) SDL_GL_DeleteContext(context);
    if (window) SDL_DestroyWindow(window);
    if (video) SDL_QuitSubSystem(SDL_INIT_VIDEO);
    context = nullptr;
    window = nullptr;
    video = false;
}
} // namespace

namespace cocos2d {
CCEGLView::CCEGLView() : bIsInit(false), m_fFrameZoomFactor(1) {}
CCEGLView::~CCEGLView() { if (view == this) view = nullptr; }
CCEGLView* CCEGLView::sharedOpenGLView() {
    if (!view) view = new CCEGLView;
    return view;
}
void CCEGLView::setFrameSize(float width,float height) {
    bIsInit = context != nullptr;
    CCEGLViewProtocol::setFrameSize(width,height);
}
void CCEGLView::setFrameZoomFactor(float factor) { m_fFrameZoomFactor=factor; }
float CCEGLView::getFrameZoomFactor() { return m_fFrameZoomFactor; }
void CCEGLView::setViewPortInPoints(float x,float y,float w,float h) {
    glViewport(int(x*m_fScaleX+m_obViewPortRect.origin.x),
               int(y*m_fScaleY+m_obViewPortRect.origin.y),int(w*m_fScaleX),int(h*m_fScaleY));
}
void CCEGLView::setScissorInPoints(float x,float y,float w,float h) {
    glScissor(int(x*m_fScaleX+m_obViewPortRect.origin.x),
              int(y*m_fScaleY+m_obViewPortRect.origin.y),int(w*m_fScaleX),int(h*m_fScaleY));
}
bool CCEGLView::isOpenGLReady() { return bIsInit; }
void CCEGLView::end() { delete this; }
void CCEGLView::swapBuffers() {} // Host presents after optional framebuffer readback.
void CCEGLView::setIMEKeyboardState(bool open) {
    if (open) SDL_StartTextInput(); else SDL_StopTextInput();
}
}

namespace gd1::cocos_linux {
bool open(unsigned width,unsigned height,std::string& error) {
    if (!width || !height || width > 8192 || height > 8192 || app) {
        error = "Invalid dimensions or an active Cocos window";
        return false;
    }
    if (SDL_InitSubSystem(SDL_INIT_VIDEO) != 0) {
        error = SDL_GetError();
        return false;
    }
    video=true;
    if (SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION,2) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION,1) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK,0) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_DOUBLEBUFFER,1) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_RED_SIZE,8) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_GREEN_SIZE,8) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_BLUE_SIZE,8) != 0 ||
        SDL_GL_SetAttribute(SDL_GL_ALPHA_SIZE,8) != 0) {
        error=SDL_GetError();
        release_window();
        return false;
    }
    window=SDL_CreateWindow("gd1recomp Cocos2d-x 2.0.4 comparison",
        SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,width,height,SDL_WINDOW_OPENGL);
    if (!window || !(context=SDL_GL_CreateContext(window))) {
        error=SDL_GetError();
        release_window();
        return false;
    }
    glewExperimental=GL_TRUE;
    GLenum glew_result=glewInit();
    // Some GLEW Linux builds report no GLX display with an SDL/EGL context,
    // after correctly populating the core OpenGL entry points.
    if ((glew_result!=GLEW_OK && glew_result!=GLEW_ERROR_NO_GLX_DISPLAY) ||
        !glCreateShader || !glBindBuffer || !glGenFramebuffers) {
        error="GLEW could not initialize the required desktop GL entry points";
        release_window();
        return false;
    }
    for (int i=0;i<8 && glGetError()!=GL_NO_ERROR;++i) {}
    int drawable_width,drawable_height;
    SDL_GL_GetDrawableSize(window,&drawable_width,&drawable_height);
    if (drawable_width<=0 || drawable_height<=0) {
        error="SDL returned an empty drawable";
        release_window();
        return false;
    }

    app=std::make_unique<HostApplication>();
    app->setResourceRootPath("./");
    auto* surface=cocos2d::CCEGLView::sharedOpenGLView();
    surface->setFrameSize(drawable_width,drawable_height);
    auto* director=cocos2d::CCDirector::sharedDirector();
    director->setOpenGLView(surface);
    director->setProjection(cocos2d::kCCDirectorProjection2D);
    director->setDisplayStats(false);
    return true;
}
bool pump_events() {
    SDL_Event event;
    while (SDL_PollEvent(&event)) {
        if (event.type==SDL_QUIT ||
            (event.type==SDL_KEYDOWN && event.key.keysym.sym==SDLK_ESCAPE))
            return false;
    }
    return true;
}
void tick() {
    if (view) cocos2d::CCDirector::sharedDirector()->mainLoop();
}
void read_pixel(int x,int y,unsigned char rgba[4]) {
    glReadPixels(x,y,1,1,GL_RGBA,GL_UNSIGNED_BYTE,rgba);
}
void present() {
    if (window) SDL_GL_SwapWindow(window);
}
void close() {
    if (view) {
        auto* director=cocos2d::CCDirector::sharedDirector();
        director->end();
        director->mainLoop(); // release Cocos-owned GL resources before SDL
    }
    app.reset();
    release_window();
}
}
