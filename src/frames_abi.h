#ifndef GD10_FRAMES_ABI_H
#define GD10_FRAMES_ABI_H

// Input order follows the pinned executable's frame dispatch and reverse comparisons.
// The per-entry addresses are non-executable original string literal locations.
#define GD10_FRAME_MAP(X) \
    X(1, 0x4a1818, "square_01_001.png") \
    X(2, 0x4a182c, "square_02_001.png") \
    X(3, 0x4a1840, "square_03_001.png") \
    X(4, 0x4a1854, "square_04_001.png") \
    X(5, 0x4a1868, "square_05_001.png") \
    X(6, 0x4a187c, "square_06_001.png") \
    X(7, 0x4a1890, "square_07_001.png") \
    X(8, 0x4a18a4, "spike_01_001.png") \
    X(39, 0x4a18b8, "spike_02_001.png") \
    X(10, 0x4a1748, "portal_01_front_001.png") \
    X(11, 0x4a1760, "portal_02_front_001.png") \
    X(12, 0x4a1778, "portal_03_front_001.png") \
    X(13, 0x4a1790, "portal_04_front_001.png") \
    X(9, 0x4a1490, "pit_01_001.png") \
    X(18, 0x4a18cc, "d_spikes_01_001.png") \
    X(19, 0x4a18e0, "d_spikes_02_001.png") \
    X(20, 0x4a18f4, "d_spikes_03_001.png") \
    X(21, 0x4a1908, "d_spikes_04_001.png") \
    X(15, 0x4a191c, "rod_01_001.png") \
    X(16, 0x4a192c, "rod_02_001.png") \
    X(17, 0x4a193c, "rod_03_001.png") \
    X(22, 0x4a194c, "edit_eeNoneBtn_001.png") \
    X(23, 0x4a1964, "edit_eeFBBtn_001.png") \
    X(24, 0x4a197c, "edit_eeFTBtn_001.png") \
    X(25, 0x4a1994, "edit_eeFLBtn_001.png") \
    X(26, 0x4a19ac, "edit_eeFRBtn_001.png") \
    X(27, 0x4a19c4, "edit_eeSUBtn_001.png") \
    X(28, 0x4a19dc, "edit_eeSDBtn_001.png") \
    X(29, 0x4a17c8, "edit_eTintBGBtn_001.png") \
    X(30, 0x4a17e0, "edit_eTintGBtn_001.png") \
    X(31, 0x4a19f4, "edit_eStartPosBtn_001.png") \
    X(34, 0x4a1a10, "edit_eLevelEndBtn_001.png") \
    X(42, 0x4a1a2c, "edit_eBGEOn_001.png") \
    X(43, 0x4a1a40, "edit_eBGEOff_001.png") \
    X(32, 0x4a1a58, "edit_eGhostEBtn_001.png") \
    X(33, 0x4a1a70, "edit_eGhostDBtn_001.png") \
    X(35, 0x4a1718, "bump_01_001.png") \
    X(36, 0x4a1480, "ring_01_001.png") \
    X(40, 0x4a1a88, "plank_01_001.png") \
    X(41, 0x4a1a9c, "chain_01_001.png")

#endif
