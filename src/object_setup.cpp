#include "object_setup.h"
using namespace cocos2d;

static const char bumpEffect[] __attribute__((section(".gd_setup_bump"))) = "bumpEffect.plist";
static const char ringEffect[] __attribute__((section(".gd_setup_ring"))) = "ringEffect.plist";
static const char portalEffect01[] __attribute__((section(".gd_setup_portal01"))) = "portalEffect01.plist";
static const char portalEffect02[] __attribute__((section(".gd_setup_portal02"))) = "portalEffect02.plist";
static const char portalEffect03[] __attribute__((section(".gd_setup_portal03"))) = "portalEffect03.plist";
static const char portalEffect04[] __attribute__((section(".gd_setup_portal04"))) = "portalEffect04.plist";
static const char editorPrefix[] __attribute__((section(".gd_setup_editor"))) = "edit_e";

void GameObject::customSetup() {
    switch (objectKey) {
        case 18: case 19: case 20: case 21:
            blendAdditive=true;
            usePlayerColor=true;
            objectType=7;
            objectZ=0;
            break;
        case 35:
            objectType=9;
            scaleModX=1.0f;
            scaleModY=1.0f;
            if (!GameManager::sharedState()->getEditMode()) {
                CCParticleSystemQuad* particle=createAndAddParticle(bumpEffect,0);
                particle->setPositionType(kCCPositionTypeGrouped);
                particleOffset=CCPoint(0.0f,-4.0f);
            }
            break;
        case 44:
            objectType=7;
            objectZ=2;
            dontTransform=true;
            disabled=true;
            break;
        case 36:
            objectType=10;
            dontTransform=true;
            tracksState=true;
            scaleModX=1.2f;
            scaleModY=1.2f;
            if (!GameManager::sharedState()->getEditMode()) {
                CCParticleSystemQuad* particle=createAndAddParticle(ringEffect,3);
                particle->setPositionType(kCCPositionTypeGrouped);
            }
            break;
        case 15: case 16: case 17:
            objectType=7;
            objectZ=-1;
            break;
        case 37:
            usePlayerColor=true;
            objectType=8;
            break;
        case 41:
            usePlayerColor=true;
            objectType=7;
            blendAdditive=true;
            break;
        case 9:
            objectType=2;
            scaleModY=0.4f;
            scaleModX=0.3f;
            break;
        case 8: case 39:
            objectType=2;
            scaleModX=0.2f;
            scaleModY=0.4f;
            break;
        case 10:
            if (!GameManager::sharedState()->getEditMode()) {
                CCParticleSystemQuad* particle=createAndAddParticle(portalEffect01,3);
                particle->setPositionType(kCCPositionTypeGrouped);
            }
            objectType=4;
            objectZ=10;
            break;
        case 11:
            if (!GameManager::sharedState()->getEditMode()) {
                CCParticleSystemQuad* particle=createAndAddParticle(portalEffect02,3);
                particle->setPositionType(kCCPositionTypeGrouped);
            }
            objectType=3;
            objectZ=10;
            break;
        case 12:
            if (!GameManager::sharedState()->getEditMode()) {
                CCParticleSystemQuad* particle=createAndAddParticle(portalEffect03,3);
                particle->setPositionType(kCCPositionTypeGrouped);
            }
            objectType=6;
            objectZ=10;
            break;
        case 13:
            if (!GameManager::sharedState()->getEditMode()) {
                CCParticleSystemQuad* particle=createAndAddParticle(portalEffect04,3);
                particle->setPositionType(kCCPositionTypeGrouped);
            }
            objectType=5;
            objectZ=10;
            break;
        case 5: case 38:
            objectType=7;
            break;
        default: {
            std::string name(frame);
            if (name.find(editorPrefix)!=~0u) {
                objectType=7;
                shouldSpawn=true;
                editorOnly=true;
                invisible=true;
            } else {
                objectType=0;
            }
            break;
        }
    }
    if (objectType==7 || objectType==8) disabled=true;
    if (objectType==1 || objectKey==8 || objectType==10) {
        collisionWidth=30.0f;
        collisionHeight=30.0f;
    }
}

static const char decorativeSpikes[] __attribute__((section(".gd_setup_d_spikes"))) = "d_spikes";
static const char bumpFrame[] __attribute__((section(".gd_setup_bump_frame"))) = "bump_01_001.png";
static const char ringFrame[] __attribute__((section(".gd_level_ring_frame"))) = "ring_01_001.png";
static const char rodPrefix[] __attribute__((section(".gd_setup_rod"))) = "rod_0";
static const char rodBallPrefix[] __attribute__((section(".gd_setup_rod_ball"))) = "rod_ball";
static const char spikePrefix[] __attribute__((section(".gd_setup_spike"))) = "spike";
static const char pitPrefix[] __attribute__((section(".gd_setup_pit"))) = "pit";
static const char portalFront01[] __attribute__((section(".gd_setup_front01"))) = "portal_01_front_001.png";
static const char portalFront02[] __attribute__((section(".gd_setup_front02"))) = "portal_02_front_001.png";
static const char portalFront03[] __attribute__((section(".gd_setup_front03"))) = "portal_03_front_001.png";
static const char portalFront04[] __attribute__((section(".gd_setup_front04"))) = "portal_04_front_001.png";
static const char portalPrefix[] __attribute__((section(".gd_setup_portal_prefix"))) = "portal_";
extern "C" bool gd10_object_string_equal(const std::string&,const std::string&);

void GameObject::setupTypeFromFrame(const char* input) {
    std::string name(input);
    if (name.find(decorativeSpikes)!=~0u) {
        blendAdditive=true;
        usePlayerColor=true;
        objectType=7;
        objectZ=0;
    } else if (gd10_object_string_equal(std::string(input),std::string(bumpFrame))) {
        objectType=9;
        if (!GameManager::sharedState()->getEditMode()) {
            CCParticleSystemQuad* particle=createAndAddParticle(bumpEffect,0);
            particle->setPositionType(kCCPositionTypeGrouped);
            particleOffset=CCPoint(0.0f,-4.0f);
        }
    } else if (gd10_object_string_equal(std::string(input),std::string(ringFrame))) {
        objectType=10;
        dontTransform=true;
        tracksState=true;
        if (!GameManager::sharedState()->getEditMode()) {
            CCParticleSystemQuad* particle=createAndAddParticle(ringEffect,3);
            particle->setPositionType(kCCPositionTypeGrouped);
        }
    } else if (name.find(rodPrefix)!=~0u) {
        objectType=7;
    } else if (name.find(rodBallPrefix)!=~0u) {
        usePlayerColor=true;
        objectType=8;
    } else if (name.find(spikePrefix)!=~0u || name.find(pitPrefix)!=~0u) {
        objectType=2;
    } else if (gd10_object_string_equal(std::string(input),std::string(portalFront01))) {
        if (!GameManager::sharedState()->getEditMode()) {
            CCParticleSystemQuad* particle=createAndAddParticle(portalEffect01,3);
            particle->setPositionType(kCCPositionTypeGrouped);
        }
        objectType=4;
    } else if (gd10_object_string_equal(std::string(input),std::string(portalFront02))) {
        if (!GameManager::sharedState()->getEditMode()) {
            CCParticleSystemQuad* particle=createAndAddParticle(portalEffect02,3);
            particle->setPositionType(kCCPositionTypeGrouped);
        }
        objectType=3;
    } else if (gd10_object_string_equal(std::string(input),std::string(portalFront03))) {
        if (!GameManager::sharedState()->getEditMode()) {
            CCParticleSystemQuad* particle=createAndAddParticle(portalEffect03,3);
            particle->setPositionType(kCCPositionTypeGrouped);
        }
        objectType=6;
    } else if (gd10_object_string_equal(std::string(input),std::string(portalFront04))) {
        if (!GameManager::sharedState()->getEditMode()) {
            CCParticleSystemQuad* particle=createAndAddParticle(portalEffect04,3);
            particle->setPositionType(kCCPositionTypeGrouped);
        }
        objectType=5;
    } else if (name.find(portalPrefix)!=~0u) {
        objectType=7;
    } else if (name.find(editorPrefix)!=~0u) {
        objectType=7;
        shouldSpawn=true;
        editorOnly=true;
        invisible=true;
    } else {
        objectType=0;
    }
}
