# Automatic checkpoint placement gates

The automatic policy has three outer gates: the shared game manager
must have a current PlayLayer, that layer must be in practice, and the
manager's automatic checkpoint option must be enabled.

The already-matched `PlayerObject::update` increments a live ship's
checkpoint step; after the count exceeds 19 it resets the step and
calls the policy (a dead player does not advance the step). The
already-matched `hitGround` hooks the cube path. The cube consumes its
landing flag even when a checkpoint is too close. A qualifying cube
mark also writes its temporary motion fields and obtains the time
through the previously verified clock helper.

The ship path first creates and retains a pending checkpoint. It commits
only after advancing strictly more than 600 horizontal game units beyond
the pending marker. The post-commit cleanup removes marker state and
releases the pending ownership, not the checkpoint already appended to
the saved array. The cube distance gate also requires strictly more than
600 beyond its previous marker, unless it has no previous checkpoint.
See [practice flow](PRACTICE-FLOW.md) for the death and cleanup order.

The policy suite overlays the existing update and landing bodies with
the new exact policy. It compares the timer boundary, dead timer, cube
and ship landing paths, no-layer and normal-mode exits, pending cleanup,
and exact state/portal accessors. The tests don't alter the original
ordinary player physics or infer a full snapshot from the portal point.
