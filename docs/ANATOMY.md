# Anatomy: how the body works (user rule from E026)

Module: `anatomy.py` (`anatomy.joints` replaces `rig.joints` in new figure code). The rig stays front on and simple;
these rules make every pose one a real body can hold.

1. **Hinges bend one way, within range.** Elbow 0 to 145 degrees, knee 0 to 140, never hyperextended. A target out
   of reach straightens the limb; a segment never stretches. Segment lengths are constant in every pose.
2. **Elbows point down, then out.** Of the two IK solutions keep the elbow that is lower and outside the body. It
   rises above the shoulder only when the hand does. A spear held upright is gripped at about elbow height, elbow
   bent near 90 degrees at the side, never a chicken wing.
3. **Midline reach.** A hand crosses the body only as far as the opposite flank (about 40 units). Two handed shafts
   are planned so both grips stay inside that reach.
4. **Weight over a foot (contrapposto).** Standing figures: the weight leg straight under the pelvis, the free leg
   relaxed with a slight knee bend, torso over the weight foot, head tilted back the other way. Never two identical
   legs.
5. **Loads pull.** Weight held at the hands (litter poles) softens both knees and keeps the torso upright; a load on
   one side tilts the torso away from it and keeps that arm straight.
6. **Seated:** thighs level, knees about 90 degrees, feet flat, spine upright. **Riding without stirrups:** legs hang
   round the barrel, knees about 60 degrees, heels below the hips.
7. **Joints are capped.** Shoulder and elbow caps are drawn between segments so a rotated limb never shows a gap.
8. **Grips (docs/HELD_OBJECTS.md).** Every held prop has a grip point and an axis; the prop is placed from the grip,
   the shaft is drawn first and the fist second (finger lines across the shaft), two handed props have both grips on
   one line. A scutum's grip is behind the boss, so that hand is hidden and the upper arm goes in behind the board.
9. **Animals:** a horse rears about its hind hooves with the hocks under the body; an elephant's legs are columns
   that bend at the knee and wrist only slightly.
