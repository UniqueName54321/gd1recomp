// Geometry Dash 1.0 (Android). Recovered methods, not full class definitions.
// Opaque spans preserve offsets only on the original 32-bit target.
typedef char arm_pointer_width_must_be_32[sizeof(void*) == 4 ? 1 : -1];

class GameObject;
class GameRateDelegate;
class LevelDownloadDelegate;
class LevelManagerDelegate;
class LevelSelectLayer;
class LevelUpdateDelegate;
class LevelUploadDelegate;
class PlayLayer;
class PremiumPopup;
namespace cocos2d { class CCLayer; }
namespace cocos2d { class CCNode; }
enum EnterEffect { EnterEffect_AbiMin = -1, EnterEffect_AbiMax = 0x7fffffff };
enum GJLevelType { GJLevelType_AbiMin = -1, GJLevelType_AbiMax = 0x7fffffff };
enum LastGameScene { LastGameScene_AbiMin = -1, LastGameScene_AbiMax = 0x7fffffff };
enum SearchType { SearchType_AbiMin = -1, SearchType_AbiMax = 0x7fffffff };
enum PlayerButton { Jump = 1, PlayerButton_AbiMax = 0x7fffffff };

class EditorUI {
    unsigned char unknown_000[0x1c0];
    unsigned int m_editMode;  // +0x1c0
public:
    unsigned int getEditMode() const;
};

unsigned int EditorUI::getEditMode() const { return m_editMode; }

class GJGameLevel {
    unsigned char unknown_000[0x128];
    int m_levelID;  // +0x128
    unsigned char unknown_12c[0x10];
    int m_userID;  // +0x13c
    int m_difficulty;  // +0x140
    int m_audioTrack;  // +0x144
    int m_ratings;  // +0x148
    int m_ratingsSum;  // +0x14c
    int m_downloads;  // +0x150
    int m_completes;  // +0x154
    bool m_isEditable;  // +0x158
    bool m_isVerified;  // +0x159
    bool m_isUploaded;  // +0x15a
    unsigned char unknown_15b[0x1];
    int m_levelVersion;  // +0x15c
    int m_gameVersion;  // +0x160
    int m_attempts;  // +0x164
    int m_normalPercent;  // +0x168
    int m_practicePercent;  // +0x16c
    int m_likes;  // +0x170
    int m_levelLength;  // +0x174
    unsigned char unknown_178[0x20];
    float m_lastEditorZoom;  // +0x198
    GJLevelType m_levelType;  // +0x19c
    unsigned int m_m_ID;  // +0x1a0
public:
    int getAttempts() const;
    int getAudioTrack() const;
    int getCompletes() const;
    int getDifficulty() const;
    int getDownloads() const;
    int getGameVersion() const;
    bool getIsEditable() const;
    bool getIsUploaded() const;
    bool getIsVerified() const;
    float getLastEditorZoom() const;
    int getLevelID() const;
    int getLevelLength() const;
    GJLevelType getLevelType() const;
    int getLevelVersion() const;
    int getLikes() const;
    unsigned int getM_ID() const;
    int getNormalPercent() const;
    int getPracticePercent() const;
    int getRatings() const;
    int getRatingsSum() const;
    int getUserID() const;
    void setAttempts(int value);
    void setAudioTrack(int value);
    void setCompletes(int value);
    void setDifficulty(int value);
    void setDownloads(int value);
    void setGameVersion(int value);
    void setLastEditorZoom(float value);
    void setLevelID(int value);
    void setLevelLength(int value);
    void setLevelType(GJLevelType value);
    void setLevelVersion(int value);
    void setLikes(int value);
    void setNormalPercent(int value);
    void setPracticePercent(int value);
    void setRatings(int value);
    void setRatingsSum(int value);
    void setUserID(int value);
};

int GJGameLevel::getAttempts() const { return m_attempts; }
int GJGameLevel::getAudioTrack() const { return m_audioTrack; }
int GJGameLevel::getCompletes() const { return m_completes; }
int GJGameLevel::getDifficulty() const { return m_difficulty; }
int GJGameLevel::getDownloads() const { return m_downloads; }
int GJGameLevel::getGameVersion() const { return m_gameVersion; }
bool GJGameLevel::getIsEditable() const { return m_isEditable; }
bool GJGameLevel::getIsUploaded() const { return m_isUploaded; }
bool GJGameLevel::getIsVerified() const { return m_isVerified; }
float GJGameLevel::getLastEditorZoom() const { return m_lastEditorZoom; }
int GJGameLevel::getLevelID() const { return m_levelID; }
int GJGameLevel::getLevelLength() const { return m_levelLength; }
GJLevelType GJGameLevel::getLevelType() const { return m_levelType; }
int GJGameLevel::getLevelVersion() const { return m_levelVersion; }
int GJGameLevel::getLikes() const { return m_likes; }
unsigned int GJGameLevel::getM_ID() const { return m_m_ID; }
int GJGameLevel::getNormalPercent() const { return m_normalPercent; }
int GJGameLevel::getPracticePercent() const { return m_practicePercent; }
int GJGameLevel::getRatings() const { return m_ratings; }
int GJGameLevel::getRatingsSum() const { return m_ratingsSum; }
int GJGameLevel::getUserID() const { return m_userID; }
void GJGameLevel::setAttempts(int value) { m_attempts = value; }
void GJGameLevel::setAudioTrack(int value) { m_audioTrack = value; }
void GJGameLevel::setCompletes(int value) { m_completes = value; }
void GJGameLevel::setDifficulty(int value) { m_difficulty = value; }
void GJGameLevel::setDownloads(int value) { m_downloads = value; }
void GJGameLevel::setGameVersion(int value) { m_gameVersion = value; }
void GJGameLevel::setLastEditorZoom(float value) { m_lastEditorZoom = value; }
void GJGameLevel::setLevelID(int value) { m_levelID = value; }
void GJGameLevel::setLevelLength(int value) { m_levelLength = value; }
void GJGameLevel::setLevelType(GJLevelType value) { m_levelType = value; }
void GJGameLevel::setLevelVersion(int value) { m_levelVersion = value; }
void GJGameLevel::setLikes(int value) { m_likes = value; }
void GJGameLevel::setNormalPercent(int value) { m_normalPercent = value; }
void GJGameLevel::setPracticePercent(int value) { m_practicePercent = value; }
void GJGameLevel::setRatings(int value) { m_ratings = value; }
void GJGameLevel::setRatingsSum(int value) { m_ratingsSum = value; }
void GJGameLevel::setUserID(int value) { m_userID = value; }

class GJSearchObject {
    unsigned char unknown_000[0x128];
    SearchType m_type;  // +0x128
    unsigned char unknown_12c[0xc];
    int m_page;  // +0x138
public:
    int getPage() const;
    SearchType getType() const;
    void setPage(int value);
    void setType(SearchType value);
};

int GJSearchObject::getPage() const { return m_page; }
SearchType GJSearchObject::getType() const { return m_type; }
void GJSearchObject::setPage(int value) { m_page = value; }
void GJSearchObject::setType(SearchType value) { m_type = value; }

class GameLevelManager {
    unsigned char unknown_000[0x150];
    unsigned int m_localLevels;  // +0x150
    unsigned char unknown_154[0x4];
    LevelManagerDelegate* m_delegate;  // +0x158
    LevelDownloadDelegate* m_dlDelegate;  // +0x15c
    LevelUploadDelegate* m_upDelegate;  // +0x160
    LevelUpdateDelegate* m_updateDelegate;  // +0x164
public:
    LevelManagerDelegate* getDelegate() const;
    LevelDownloadDelegate* getDlDelegate() const;
    unsigned int getLocalLevels() const;
    LevelUploadDelegate* getUpDelegate() const;
    LevelUpdateDelegate* getUpdateDelegate() const;
    void setDelegate(LevelManagerDelegate* value);
    void setDlDelegate(LevelDownloadDelegate* value);
    void setUpDelegate(LevelUploadDelegate* value);
    void setUpdateDelegate(LevelUpdateDelegate* value);
};

LevelManagerDelegate* GameLevelManager::getDelegate() const { return m_delegate; }
LevelDownloadDelegate* GameLevelManager::getDlDelegate() const { return m_dlDelegate; }
unsigned int GameLevelManager::getLocalLevels() const { return m_localLevels; }
LevelUploadDelegate* GameLevelManager::getUpDelegate() const { return m_upDelegate; }
LevelUpdateDelegate* GameLevelManager::getUpdateDelegate() const { return m_updateDelegate; }
void GameLevelManager::setDelegate(LevelManagerDelegate* value) { m_delegate = value; }
void GameLevelManager::setDlDelegate(LevelDownloadDelegate* value) { m_dlDelegate = value; }
void GameLevelManager::setUpDelegate(LevelUploadDelegate* value) { m_upDelegate = value; }
void GameLevelManager::setUpdateDelegate(LevelUpdateDelegate* value) { m_updateDelegate = value; }

class GameManager {
    unsigned char unknown_000[0x150];
    PlayLayer* m_playLayer;  // +0x150
    LevelSelectLayer* m_levelSelectLayer;  // +0x154
    bool m_mainMenuActive;  // +0x158
    unsigned char unknown_159[0x3];
    PremiumPopup* m_premiumPopup;  // +0x15c
    bool m_gameCenterEnabled;  // +0x160
    bool m_firstSetup;  // +0x161
    bool m_showedFirstTutorial;  // +0x162
    unsigned char unknown_163[0x9];
    bool m_musicEnabled;  // +0x16c
    bool m_fxEnabled;  // +0x16d
    bool m_didRateGame;  // +0x16e
    bool m_wasHigh;  // +0x16f
    bool m_editMode;  // +0x170
    unsigned char unknown_171[0x3];
    LastGameScene m_lastScene;  // +0x174
    bool m_returnToSearch;  // +0x178
    unsigned char unknown_179[0x3];
    int m_playerFrame;  // +0x17c
    int m_playerColor;  // +0x180
    int m_playerColor2;  // +0x184
    bool m_autoCheckpoints;  // +0x188
    bool m_showSongMarkers;  // +0x189
    bool m_showBPMMarkers;  // +0x18a
    bool m_clickedGarage;  // +0x18b
    bool m_clickedEditor;  // +0x18c
    bool m_clickedName;  // +0x18d
    bool m_showedEditorGuide;  // +0x18e
    unsigned char unknown_18f[0x1];
    GameRateDelegate* m_rateDelegate;  // +0x190
public:
    bool getAutoCheckpoints() const;
    bool getClickedEditor() const;
    bool getClickedGarage() const;
    bool getClickedName() const;
    bool getDidRateGame() const;
    bool getEditMode() const;
    bool getFirstSetup() const;
    bool getFxEnabled() const;
    bool getGameCenterEnabled() const;
    LastGameScene getLastScene() const;
    LevelSelectLayer* getLevelSelectLayer() const;
    bool getMainMenuActive() const;
    bool getMusicEnabled() const;
    PlayLayer* getPlayLayer() const;
    int getPlayerColor() const;
    int getPlayerColor2() const;
    int getPlayerFrame() const;
    PremiumPopup* getPremiumPopup() const;
    GameRateDelegate* getRateDelegate() const;
    bool getReturnToSearch() const;
    bool getShowBPMMarkers() const;
    bool getShowSongMarkers() const;
    bool getShowedEditorGuide() const;
    bool getShowedFirstTutorial() const;
    bool getWasHigh() const;
    void setLastScene(LastGameScene value);
    void setLevelSelectLayer(LevelSelectLayer* value);
    void setPlayLayer(PlayLayer* value);
    void setPlayerColor(int value);
    void setPlayerColor2(int value);
    void setPlayerFrame(int value);
    void setPremiumPopup(PremiumPopup* value);
    void setRateDelegate(GameRateDelegate* value);
    int getNextLevel(int level, int type);
};

bool GameManager::getAutoCheckpoints() const { return m_autoCheckpoints; }
bool GameManager::getClickedEditor() const { return m_clickedEditor; }
bool GameManager::getClickedGarage() const { return m_clickedGarage; }
bool GameManager::getClickedName() const { return m_clickedName; }
bool GameManager::getDidRateGame() const { return m_didRateGame; }
bool GameManager::getEditMode() const { return m_editMode; }
bool GameManager::getFirstSetup() const { return m_firstSetup; }
bool GameManager::getFxEnabled() const { return m_fxEnabled; }
bool GameManager::getGameCenterEnabled() const { return m_gameCenterEnabled; }
LastGameScene GameManager::getLastScene() const { return m_lastScene; }
LevelSelectLayer* GameManager::getLevelSelectLayer() const { return m_levelSelectLayer; }
bool GameManager::getMainMenuActive() const { return m_mainMenuActive; }
bool GameManager::getMusicEnabled() const { return m_musicEnabled; }
PlayLayer* GameManager::getPlayLayer() const { return m_playLayer; }
int GameManager::getPlayerColor() const { return m_playerColor; }
int GameManager::getPlayerColor2() const { return m_playerColor2; }
int GameManager::getPlayerFrame() const { return m_playerFrame; }
PremiumPopup* GameManager::getPremiumPopup() const { return m_premiumPopup; }
GameRateDelegate* GameManager::getRateDelegate() const { return m_rateDelegate; }
bool GameManager::getReturnToSearch() const { return m_returnToSearch; }
bool GameManager::getShowBPMMarkers() const { return m_showBPMMarkers; }
bool GameManager::getShowSongMarkers() const { return m_showSongMarkers; }
bool GameManager::getShowedEditorGuide() const { return m_showedEditorGuide; }
bool GameManager::getShowedFirstTutorial() const { return m_showedFirstTutorial; }
bool GameManager::getWasHigh() const { return m_wasHigh; }
void GameManager::setLastScene(LastGameScene value) { m_lastScene = value; }
void GameManager::setLevelSelectLayer(LevelSelectLayer* value) { m_levelSelectLayer = value; }
void GameManager::setPlayLayer(PlayLayer* value) { m_playLayer = value; }
void GameManager::setPlayerColor(int value) { m_playerColor = value; }
void GameManager::setPlayerColor2(int value) { m_playerColor2 = value; }
void GameManager::setPlayerFrame(int value) { m_playerFrame = value; }
void GameManager::setPremiumPopup(PremiumPopup* value) { m_premiumPopup = value; }
void GameManager::setRateDelegate(GameRateDelegate* value) { m_rateDelegate = value; }
int GameManager::getNextLevel(int level, int type) { return level + 1; }

class GameObject {
    unsigned char unknown_000[0x272];
    bool m_active;  // +0x272
    unsigned char unknown_273[0x31];
    float m_scaleModX;  // +0x2a4
    float m_scaleModY;  // +0x2a8
    int m_m_ID;  // +0x2ac
    unsigned int m_type;  // +0x2b0
    int m_sectionIdx;  // +0x2b4
    bool m_shouldSpawn;  // +0x2b8
    unsigned char unknown_2b9[0x1b];
    float m_startX;  // +0x2d4
    unsigned char unknown_2d8[0x8];
    bool m_blendAdditive;  // +0x2e0
    bool m_usePlayerColor;  // +0x2e1
    bool m_isDisabled;  // +0x2e2
    unsigned char unknown_2e3[0x1];
    float m_startRotation;  // +0x2e4
    float m_startScaleX;  // +0x2e8
    float m_startScaleY;  // +0x2ec
    bool m_shouldHide;  // +0x2f0
    unsigned char unknown_2f1[0x3];
    float m_spawnX;  // +0x2f4
    bool m_isInvisible;  // +0x2f8
    unsigned char unknown_2f9[0x3];
    int m_enterEffect;  // +0x2fc
    unsigned char unknown_300[0x4];
    float m_tintDuration;  // +0x304
    int m_objectKey;  // +0x308
    bool m_dontTransform;  // +0x30c
    bool m_hasBeenActivated;  // +0x30d
    bool m_powered;  // +0x30e
    unsigned char unknown_30f[0x1];
    int m_objectZ;  // +0x310
    cocos2d::CCNode* m_objectParent;  // +0x314
public:
    bool getBlendAdditive() const;
    bool getDontTransform() const;
    int getEnterEffect() const;
    bool getHasBeenActivated() const;
    bool getIsDisabled() const;
    bool getIsInvisible() const;
    int getM_ID() const;
    int getObjectKey() const;
    cocos2d::CCNode* getObjectParent() const;
    int getObjectZ() const;
    float getScaleModX() const;
    float getScaleModY() const;
    int getSectionIdx() const;
    bool getShouldHide() const;
    bool getShouldSpawn() const;
    float getSpawnXPos() const;
    float getStartRotation() const;
    float getStartScaleX() const;
    float getStartScaleY() const;
    bool getStateVar() const;
    float getTintDuration() const;
    unsigned int getType() const;
    bool getUsePlayerColor() const;
    void setEnterEffect(int value);
    void setM_ID(int value);
    void setObjectKey(int value);
    void setObjectParent(cocos2d::CCNode* value);
    void setObjectZ(int value);
    void setScaleModX(float value);
    void setScaleModY(float value);
    void setSectionIdx(int value);
    void setStartRotation(float value);
    void setStartScaleX(float value);
    void setStartScaleY(float value);
    void setTintDuration(float value);
    void calculateSpawnXPos();
    void resetObject();
    void triggerActivated();
    void powerOnObject();
    void powerOffObject();
};

bool GameObject::getBlendAdditive() const { return m_blendAdditive; }
bool GameObject::getDontTransform() const { return m_dontTransform; }
int GameObject::getEnterEffect() const { return m_enterEffect; }
bool GameObject::getHasBeenActivated() const { return m_hasBeenActivated; }
bool GameObject::getIsDisabled() const { return m_isDisabled; }
bool GameObject::getIsInvisible() const { return m_isInvisible; }
int GameObject::getM_ID() const { return m_m_ID; }
int GameObject::getObjectKey() const { return m_objectKey; }
cocos2d::CCNode* GameObject::getObjectParent() const { return m_objectParent; }
int GameObject::getObjectZ() const { return m_objectZ; }
float GameObject::getScaleModX() const { return m_scaleModX; }
float GameObject::getScaleModY() const { return m_scaleModY; }
int GameObject::getSectionIdx() const { return m_sectionIdx; }
bool GameObject::getShouldHide() const { return m_shouldHide; }
bool GameObject::getShouldSpawn() const { return m_shouldSpawn; }
float GameObject::getSpawnXPos() const { return m_spawnX; }
float GameObject::getStartRotation() const { return m_startRotation; }
float GameObject::getStartScaleX() const { return m_startScaleX; }
float GameObject::getStartScaleY() const { return m_startScaleY; }
bool GameObject::getStateVar() const { return m_powered; }
float GameObject::getTintDuration() const { return m_tintDuration; }
unsigned int GameObject::getType() const { return m_type; }
bool GameObject::getUsePlayerColor() const { return m_usePlayerColor; }
void GameObject::setEnterEffect(int value) { m_enterEffect = value; }
void GameObject::setM_ID(int value) { m_m_ID = value; }
void GameObject::setObjectKey(int value) { m_objectKey = value; }
void GameObject::setObjectParent(cocos2d::CCNode* value) { m_objectParent = value; }
void GameObject::setObjectZ(int value) { m_objectZ = value; }
void GameObject::setScaleModX(float value) { m_scaleModX = value; }
void GameObject::setScaleModY(float value) { m_scaleModY = value; }
void GameObject::setSectionIdx(int value) { m_sectionIdx = value; }
void GameObject::setStartRotation(float value) { m_startRotation = value; }
void GameObject::setStartScaleX(float value) { m_startScaleX = value; }
void GameObject::setStartScaleY(float value) { m_startScaleY = value; }
void GameObject::setTintDuration(float value) { m_tintDuration = value; }
void GameObject::calculateSpawnXPos() { m_spawnX = m_startX; }
void GameObject::resetObject() { m_hasBeenActivated = false; }
void GameObject::triggerActivated() { m_hasBeenActivated = true; }
void GameObject::powerOnObject() { m_powered = true; if (m_active) return; m_active = true; }
void GameObject::powerOffObject() { if (!m_active) return; m_active = false; }

class GameSoundManager {
    unsigned char unknown_000[0x134];
    unsigned int m_state;  // +0x134
    float m_bGVol;  // +0x138
public:
    float getBGVol() const;
    unsigned int getState() const;
    void setBGVol(float value);
};

float GameSoundManager::getBGVol() const { return m_bGVol; }
unsigned int GameSoundManager::getState() const { return m_state; }
void GameSoundManager::setBGVol(float value) { m_bGVol = value; }

class LevelEditorLayer {
    unsigned char unknown_000[0x154];
    int m_objectCount;  // +0x154
    unsigned int m_gameLayer;  // +0x158
    unsigned int m_level;  // +0x15c
    unsigned int m_levelSettings;  // +0x160
    unsigned int m_levelDistance;  // +0x164
public:
    unsigned int getGameLayer() const;
    unsigned int getLevel() const;
    unsigned int getLevelDistance() const;
    unsigned int getLevelSettings() const;
    int getObjectCount() const;
    void setObjectCount(int value);
};

unsigned int LevelEditorLayer::getGameLayer() const { return m_gameLayer; }
unsigned int LevelEditorLayer::getLevel() const { return m_level; }
unsigned int LevelEditorLayer::getLevelDistance() const { return m_levelDistance; }
unsigned int LevelEditorLayer::getLevelSettings() const { return m_levelSettings; }
int LevelEditorLayer::getObjectCount() const { return m_objectCount; }
void LevelEditorLayer::setObjectCount(int value) { m_objectCount = value; }

class LevelSettingsObject {
    unsigned char unknown_000[0x130];
    int m_audioTrack;  // +0x130
public:
    int getAudioTrack() const;
    void setAudioTrack(int value);
};

int LevelSettingsObject::getAudioTrack() const { return m_audioTrack; }
void LevelSettingsObject::setAudioTrack(int value) { m_audioTrack = value; }

class PlayLayer {
    unsigned char unknown_000[0x154];
    EnterEffect m_activeEnterEffect;  // +0x154
    unsigned char unknown_158[0x80];
    bool m_cameraShaking;  // +0x1d8
    unsigned char unknown_1d9[0xb];
    unsigned int m_gEM;  // +0x1e4
    unsigned int m_uILayer;  // +0x1e8
    unsigned int m_player;  // +0x1ec
    unsigned int m_level;  // +0x1f0
    unsigned char unknown_1f4[0x20];
    bool m_testMode;  // +0x214
    bool m_practiceMode;  // +0x215
    unsigned char unknown_216[0x2];
    unsigned int m_batchNode;  // +0x218
    unsigned int m_batchNodeAdd;  // +0x21c
    unsigned int m_gameLayer;  // +0x220
    unsigned char unknown_224[0x3];
    bool m_cleanReset;  // +0x227
    unsigned char unknown_228[0x20];
    unsigned int m_attempts;  // +0x248
    int m_jumps;  // +0x24c
    unsigned int m_clkTimer;  // +0x250
public:
    unsigned int getAttempts() const;
    unsigned int getBatchNode() const;
    unsigned int getBatchNodeAdd() const;
    bool getCleanReset() const;
    unsigned int getClkTimer() const;
    unsigned int getGEM() const;
    unsigned int getGameLayer() const;
    int getJumps() const;
    unsigned int getLevel() const;
    unsigned int getPlayer() const;
    bool getPracticeMode() const;
    bool getTestMode() const;
    unsigned int getUILayer() const;
    void setActiveEnterEffect(EnterEffect value);
    void setJumps(int value);
    void stopCameraShake();
};

unsigned int PlayLayer::getAttempts() const { return m_attempts; }
unsigned int PlayLayer::getBatchNode() const { return m_batchNode; }
unsigned int PlayLayer::getBatchNodeAdd() const { return m_batchNodeAdd; }
bool PlayLayer::getCleanReset() const { return m_cleanReset; }
unsigned int PlayLayer::getClkTimer() const { return m_clkTimer; }
unsigned int PlayLayer::getGEM() const { return m_gEM; }
unsigned int PlayLayer::getGameLayer() const { return m_gameLayer; }
int PlayLayer::getJumps() const { return m_jumps; }
unsigned int PlayLayer::getLevel() const { return m_level; }
unsigned int PlayLayer::getPlayer() const { return m_player; }
bool PlayLayer::getPracticeMode() const { return m_practiceMode; }
bool PlayLayer::getTestMode() const { return m_testMode; }
unsigned int PlayLayer::getUILayer() const { return m_uILayer; }
void PlayLayer::setActiveEnterEffect(EnterEffect value) { m_activeEnterEffect = value; }
void PlayLayer::setJumps(int value) { m_jumps = value; }
void PlayLayer::stopCameraShake() { m_cameraShaking = false; }

class PlayerObject {
    unsigned char unknown_000[0x353];
    bool m_buttonHeld;  // +0x353
    unsigned char unknown_354[0x3];
    bool m_buttonQueued;  // +0x357
    unsigned char unknown_358[0x74];
    bool m_flyMode;  // +0x3cc
    bool m_gravityFlipped;  // +0x3cd
    bool m_isDead;  // +0x3ce
    unsigned char unknown_3cf[0x41];
    cocos2d::CCLayer* m_gameLayer;  // +0x410
    bool m_onGround;  // +0x414
    bool m_isLocked;  // +0x415
    unsigned char unknown_416[0x22];
    GameObject* m_touchedRing;  // +0x438
    GameObject* m_portalObject;  // +0x43c
    bool m_hasJumped;  // +0x440
    bool m_hasRingJumped;  // +0x441
public:
    bool getFlyMode() const;
    cocos2d::CCLayer* getGameLayer() const;
    bool getGravityFlipped() const;
    bool getHasJumped() const;
    bool getHasRingJumped() const;
    bool getIsDead() const;
    bool getIsLocked() const;
    bool getOnGround() const;
    GameObject* getPortalObject() const;
    GameObject* getTouchedRing() const;
    void setGameLayer(cocos2d::CCLayer* value);
    void setPortalObject(GameObject* value);
    void setTouchedRing(GameObject* value);
    int flipMod();
    void pushButton(PlayerButton button);
    void releaseButton(PlayerButton button);
};

bool PlayerObject::getFlyMode() const { return m_flyMode; }
cocos2d::CCLayer* PlayerObject::getGameLayer() const { return m_gameLayer; }
bool PlayerObject::getGravityFlipped() const { return m_gravityFlipped; }
bool PlayerObject::getHasJumped() const { return m_hasJumped; }
bool PlayerObject::getHasRingJumped() const { return m_hasRingJumped; }
bool PlayerObject::getIsDead() const { return m_isDead; }
bool PlayerObject::getIsLocked() const { return m_isLocked; }
bool PlayerObject::getOnGround() const { return m_onGround; }
GameObject* PlayerObject::getPortalObject() const { return m_portalObject; }
GameObject* PlayerObject::getTouchedRing() const { return m_touchedRing; }
void PlayerObject::setGameLayer(cocos2d::CCLayer* value) { m_gameLayer = value; }
void PlayerObject::setPortalObject(GameObject* value) { m_portalObject = value; }
void PlayerObject::setTouchedRing(GameObject* value) { m_touchedRing = value; }
int PlayerObject::flipMod() { return m_gravityFlipped ? -1 : 1; }
// Behavioral reconstruction only; not byte-matching.
void PlayerObject::pushButton(PlayerButton button) { if (m_isLocked) return; switch (button) { case Jump: m_buttonHeld = true; m_buttonQueued = true; break; default: return; } }
void PlayerObject::releaseButton(PlayerButton button) { if (button == Jump) { m_buttonHeld = false; m_buttonQueued = false; } }
