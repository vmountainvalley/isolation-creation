import C1J6AuthBoundary
open C1J6AuthBoundary
example : ValidTag fixtureVerifier 8 fixturePins 0 forgedVote wrongDomainTag := by decide
