# Video 1 Transcript — How I Built It With AI

- **Student:** Brianna Stroble
- **Course:** FIN 43900 — Fall 2026
- **Institution:** Purdue University
- **Recording date:** December 9, 2026
- **YouTube:** https://youtu.be/V_A0S8HMiwQ
- **Original Teams recording duration:** 5 minutes, 15 seconds

**Transcription editing disclosure:** This transcript was generated from the original Microsoft Teams recording and lightly edited with AI assistance to correct automated transcription errors, spelling, punctuation, capitalization, and financial terminology. The original presentation content and sequence have been preserved. Substantive factual clarifications are identified separately.

## Transcript

**Brianna Jane Stroble — 0:04**

Hi, my name is Brianna Stroble, and this is my FIN 43900 Capstone project. Throughout this project, I used ChatGPT and Codex to assist with software development, testing, documentation, and reviewing financial evidence. I also integrated Purdue GenAI Studio directly into my application. My saved artifacts distinguished the original AI responses from the human-approved corrections. The financial analysis and final decision are my own, and this project is for educational purposes only and not investment advice.

Rather than building an entirely new financial system, I wanted to build upon the work I had already completed throughout the semester. My first project focused on corporate finance and valuing ADM, while my second project focused on managing a $50 million scholarship endowment. I used AI to help identify which parts of those projects could be reused and how they could be connected.

I ultimately integrated the two projects through the 10-year Treasury rate, which affects ADM's valuation and serves as a governance signal to the endowment. This allowed me to preserve my previous financial work while creating one integrated decision-making system.

In addition to using AI to help develop the application, I incorporated a generative AI component directly into the system through Purdue GenAI Studio. The application builds a structured evidence packet containing the financial results, assumptions, compliance checks, and limitations. That information is then provided to the AI for qualitative evidence review. The purpose of the AI is not to calculate financial results or make the final investment decision. Instead, it helps identify contradictions, missing information, potential risks, and conditions that the committee should consider. This qualitative review is a required part of an AI-reviewed committee packet.

One of the most important parts of this project was learning that AI can provide an answer that sounds reasonable but is actually incorrect. In my original AI response, the model questioned whether the partial DGS10 update satisfied the governance threshold for a full cost-of-capital refresh. I challenged this because the governance threshold applies specifically to the scholarship endowment. ADM uses the Treasury rate to calculate its cost of equity and valuation, but the endowment's governance threshold does not determine whether ADM needs a full valuation refresh. Although both components use the same financial input, they use it for different purposes. I decided to modify the AI response rather than accept it as written because some of its observations were useful, but its reasoning needed to be corrected.

Throughout the development process, I completed three live requests through Purdue GenAI Studio. All three original responses were rejected by the validation guard. Rather than deleting the unsuccessful responses or continuing until I received an answer that looked correct, I preserved the original prompts, responses, validation results, and subsequent corrections. This creates a transparent record of what the AI actually produced and how its output was evaluated. Some of the rejection reasons involved formatting requirements, while others involved more meaningful financial reasoning errors and missing limitations.

To reduce the risk of accepting unsupported AI claims, I developed an output guard with AI-assisted coding. The guard checks the structure of the response, evidence references, unsupported numerical claims, compliance classifications, required limitations, and language that could incorrectly authorize financial implementation. It also checks whether the AI incorrectly connects ADM's valuation to the ETF portfolio or confuses the different roles of the Treasury rate. However, passing these automated checks does not prove that every qualitative statement is correct. Human review is still necessary.

Even after revising the prompt and guard, the final live AI response still contained contradictory reasoning. In one section, it correctly explained that the endowment's governance threshold does not determine whether ADM needs a full cost-of-capital refresh. However, later in the response, it connected the two again. This reinforced the importance of reviewing the entire response rather than assuming that one correct statement means the rest of the analysis is reliable.

I reviewed the remaining issues, documented my reasoning, and approved a corrected version only after necessary changes were made. The finalized correction is clearly labeled as a human-corrected artifact rather than an original live AI response. I approved it for limited evidence review, but that approval does not authorize a financial transaction or establish that the overall committee packet is complete.

My biggest takeaway from this project is that AI can be extremely helpful when developing and reviewing financial systems, but it still requires validation, financial understanding, and human judgment. Ultimately, I remain responsible for the analysis and the final recommendations presented in my project.
