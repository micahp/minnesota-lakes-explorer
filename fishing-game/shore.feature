Feature: Discover a lake through virtual fishing
  Background:
    Given I am playing Northwoods without a wallet

  @J1
  Scenario Outline: Keep the first visit a mystery
    Given I have never landed a fish at this lake
    When I select "<light>" and open the journal
    Then I see how to earn my first sticker
    And no roster, species total, survey count or named hint appears visually or to a screen reader
    Examples:
      | light |
      | Day   |
      | Dusk  |
      | Dawn  |

  @J1 @J3
  Scenario: Research is optional
    Given I read a lake's species in the real catch app
    When I return to Play without landing a fish
    Then my virtual journal for that lake remains empty

  @J2
  Scenario Outline: A miss keeps the mystery
    Given a fish is approaching my float
    When I <action>
    Then I can cast again without seeing its name or earning an entry
    Examples:
      | action                              |
      | pull during a nibble                |
      | wait until the bite window expires  |
      | switch lakes before setting the hook |

  @J2 @J3
  Scenario: My first walleye at Minnetonka
    Given my Minnetonka journal is empty
    When I land a walleye
    Then I see a first-catch reveal with the walleye artwork
    And reopening the game shows that same picture once with count 1
    And no real catch report or transaction was created

  @J3
  Scenario: A repeat stays local
    Given I have caught one walleye at Minnetonka and none at Leech
    When I land a second walleye at Minnetonka
    Then one walleye card shows count 2 at Minnetonka
    And Leech still hides walleye until I land one there

  @J3
  Scenario: Saving is denied
    Given browser storage cannot be written
    When I land a fish
    Then I see a session-only warning and can still inspect the catch

  @J4
  Scenario: Read during a bite
    Given the float has just submerged
    When I open the journal for ten seconds and close it
    Then I have the remaining hook time for the original fish

  @W1 @planned
  Scenario Outline: Walk without casting
    Given I stand near a dock
    When I use "<control>" to approach the dock and release
    Then my feet stop on the walkable surface without clipping into the dock or water
    And the camera keeps the angler visible without triggering a cast
    Examples:
      | control |
      | drag    |
      | arrows  |

  @W2 @planned
  Scenario: The fish has to reach the float
    Given trees sway and ripples move while my phone is muted
    When I cast beyond the attention range of every shadow
    Then no bite occurs and I can retrieve my line
    When I cast ahead of a nearby shadow
    Then it swims continuously to the float before nibbling
    And only full submersion signals a hook opportunity

  @W3 @W4 @planned
  Scenario: Interrupt the celebration
    Given I hook a fish during a full dip
    When its species model reaches the angler's hands
    And I tap skip twice and immediately reload
    Then exactly one catch is saved with its matching sticker
    And I return to a safe walkable spot with no active cast

  @W3 @planned
  Scenario: Reduced motion
    Given I prefer reduced motion
    When I land a new species
    Then a still catch portrait and sticker replace camera movement
    And I may inspect the entry or cast again at my own pace

  @W1
  Scenario: Solid landmarks are not walkable
    Given I am walking the Minnetonka shore
    When I approach the boathouse, a boulder or the pier bench
    Then my body cannot enter that obstacle
    And I can walk around it on valid ground

  @W2
  Scenario: Discover any supported local fish
    Given the full curated Minnetonka survey pool is available
    When a landed fish is replaced by a new shadow
    Then the replacement species is drawn from the positive survey counts
    And its name remains hidden until landed

  @W4
  Scenario: Navigate between 3D and stationary shores
    Given I am at the 3D Minnetonka shore
    When I choose another launch lake
    Then its stationary fishing experience opens
    And I can return to Minnetonka and choose the 3D shore
    And my virtual journal remains lake-specific

  @W1 @W3
  Scenario: The angler has a coherent body throughout gameplay
    Given I see the angler from behind on the shore
    When the angler walks, turns, stops, casts, hooks and presents a fish
    Then arms remain attached at the shoulders and legs at the hips
    And the elbows and knees bend without changing bone lengths
    And each foot remains attached to its ankle
    And the fishing rod follows the gripping hand
    And the landed fish is supported by both hands
    And the camera keeps the angler in view
    # Visual review required: bone-length checks alone do not establish
    # mesh quality, ground contact, natural animation or publication readiness.
