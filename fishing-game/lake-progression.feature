@planned
Feature: Lake exploration and participation

Rule: Explore real places without spoiling the discovery journal

  Scenario: Recognize the regional park
    Given a reviewed map of Lake Minnetonka Regional Park
    When I walk from the starting shore to the pier
    Then the shore, pier, launch and boathouse match their mapped relative positions
    And I can see my location without a list of undiscovered species

  Scenario: Earn and return a canoe without a wallet
    Given I have completed the first canoe milestone entirely from shore
    And I have no wallet or lake NFT
    When I board at the launch and paddle to a sheltered fishing area
    Then I can cast from the canoe beyond the original shoreline range
    When I return to the landing and disembark
    Then my discoveries persist in the same lake journal

  Scenario: Recover a stranded session
    Given I last saved offshore and the route is no longer available
    When I resume
    Then I appear at a safe landing with my discoveries and canoe access intact

  Scenario: Reviewed community evidence changes a future roster
    Given a new observation has passed review and been approved for a roster update
    When a new roster version includes that species
    Then its provenance remains distinct from official surveys
    And my existing journal does not reveal it before I land it

@simulation
Rule: Attribute fishing activity to a lake and its eligible NFT holder

  Scenario: A verified catch rewards two roles once
    Given another angler submits a real catch at Minnetonka
    And a different account holds its NFT at acceptance
    When the accepted event is processed twice
    Then one community observation is recorded
    And the simulated ledger has one angler credit and one holder credit
    And the public activity view excludes exact coordinates

  Scenario: A transfer does not reassign a prior event
    Given a catch was accepted at a recorded ownership block
    When the NFT transfers before the simulation runs
    Then the original eligible holder receives the simulated credit once

  Scenario: An unminted lake remains playable
    Given a lake has reviewed game evidence and no NFT binding
    When I land a virtual fish
    Then my journal updates without a holder credit or a physical observation

  Scenario: A validated virtual achievement remains separate
    Given a server validated a virtual milestone eligible under the simulation rules
    When the simulation attributes it to a lake with a distinct eligible holder
    Then both roles receive simulated credits within the configured limits
    And the physical observation count is unchanged

  Scenario Outline: Block unsupported rewards
    Given the submitted evidence is "<case>"
    When eligibility is evaluated
    Then no new credits are issued
    And the reason is recorded
    Examples:
      | case                     |
      | edited local game save   |
      | duplicate catch photo    |
      | unreviewed species claim |
      | disputed ownership       |
