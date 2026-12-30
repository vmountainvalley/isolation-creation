import C1J6PartialLock
open C1J6PartialLock

-- False: the new-value lock allows a prepare without a literal citation.
example : ConditionalNoFraming.Justifies oldCommit newPrepare := by
  decide
