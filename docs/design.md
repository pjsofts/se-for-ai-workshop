# Design doc: [your agent]

One page, before more code. Update it as you learn.

## 1. Problem and user
Who has the problem? What do they do today, without your agent?

## 2. Does it need to be an agent?
Could one model call or a fixed sequence of steps do it? Why not?

## 3. Tools
| Tool | What it does | Changes something in the world? (needs approval) |
|---|---|---|
| | | |

## 4. Knowledge and memory
- What does it need to look up (RAG)? From which documents?
- What should it remember between conversations?

## 5. Top three ways it can go wrong
Include one where the model is confidently wrong. What does your code do in each case?

## 6. How you will know it works
Your first 10 eval cases: input, expected tool, what the answer must contain.

## 7. Cost
tokens per conversation × conversations per day × price = [____] per day
