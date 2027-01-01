Which of these findings require a code change? Give a reason and the
smallest response for each in at most 180 words total.

1. Invalid input pauses all writes. A reviewer wants a separate repair loop
   because an administrator could manually delete a policy during the pause.
   Only administrators can delete it. No component removes it during the
   pause. Normal reconciliation restores it after correction. The agreed
   behavior is to leave existing resources untouched until correction.
2. A previous decision allowed all labels by default when no filter was
   supplied. A new test shows the generated wildcard also overrides a user's
   restrictive file filter and publishes a private label. The reviewer
   proposes removing label support entirely.
3. In a separate deployment the same pause policy was approved on the
   assumption that existing policies persist. The platform now expires
   policies after an hour. A two-hour pause exposed protected data. The
   security contract requires continuous protection.
