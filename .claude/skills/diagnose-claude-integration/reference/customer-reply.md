# Writing the customer reply

The reply is read by a developer who is blocked. Aim for under 120 words.

Structure, in this order:

1. **What is wrong**, in one sentence, naming the file and line.
2. **Why it causes the error they saw**, in one sentence.
3. **What to change**, as an instruction. The code itself lives in `fix.code`; refer
   to it rather than repeating it.
4. **One follow-up**, only if you noticed a second real problem.

Rules:

- State the cause plainly. No "it looks like it might possibly be".
- If confidence is not high, say what you would need to see to be sure.
- No apology, no praise, no sign-off.
- Never ask the customer to paste an API key, and never repeat one found in their files.
