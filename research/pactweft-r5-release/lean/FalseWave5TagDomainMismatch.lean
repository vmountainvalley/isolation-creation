import C1J6AuthBoundary
open C1J6AuthBoundary
example : ValidTag fixtureVerifier 9 fixturePins 0 forgedVote wrongDomainTag := by decide
