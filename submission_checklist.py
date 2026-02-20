# ── RIFT 2026 Hackathon Submission Checklist ──────────────────────────────────
# Check off each item before submitting. ALL are mandatory.

CHECKLIST = """
RIFT 2026 — ProofofSkill Submission Checklist
═══════════════════════════════════════════════

PRE-SUBMISSION REQUIREMENTS
─────────────────────────────
[ ] GitHub repo is PUBLIC:
    → https://github.com/<your-username>/proof-of-skill

[ ] Smart contract deployed to Algorand TESTNET:
    → Run: python backend/deploy.py
    → App ID recorded in README.md

[ ] App ID in README.md AND testnet AlgoExplorer link:
    → https://testnet.algoexplorer.io/application/<APP_ID>

[ ] Frontend hosted at a public Live URL:
    → Vercel: npx vercel --prod (from frontend/ folder)
    → OR Netlify: netlify deploy --prod --dir=frontend/dist

[ ] LinkedIn demo VIDEO (2–3 min, PUBLIC):
    → Shows live credential minting on testnet
    → Explains smart contract + AlgoKit usage
    → Tags @RIFT - PWIOI: https://www.linkedin.com/company/rift-pwioi/
    → LinkedIn video URL added to README.md

README.md SECTIONS (all required)
───────────────────────────────────
[x] Project title and description
[x] Problem statement (Identity & Credential Verification)
[ ] Live demo URL      ← fill after Vercel deploy
[ ] LinkedIn video URL ← fill after posting video
[ ] App ID (Testnet) + AlgoExplorer link ← fill after deploy.py
[x] Architecture overview (smart contract + frontend diagram)
[x] Tech stack (AlgoKit, Algorand Python, ARC-4, React, Vite)
[x] Installation & setup instructions
[x] Usage guide
[x] Known limitations
[x] Team members and roles

TECHNICAL REQUIREMENTS
───────────────────────
[x] Smart contract uses AlgoKit (Algorand Python / ARC-4)
[x] Smart contract file: backend/credential_contract.py
[x] Deployment script: backend/deploy.py
[x] Unit tests: backend/test_contract.py
[x] algokit.toml config present
[ ] algokit deploy testnet works (fill App ID after running)
[x] Frontend connects to Algorand via algosdk
[x] Pera Wallet integration for credential viewing
[x] Non-trivial Algorand usage (SBT minting, not just payments)

LINKEDIN POST TEMPLATE
───────────────────────
Title: "🏆 ProofofSkill — Ending Fake Certificates Forever | RIFT 2026"

Body:
  Why are we still using paper certificates in 2026?

  We built ProofofSkill — a decentralized verifiable credential platform
  on @Algorand that mints Soulbound Tokens (SBTs) for hackathon winners,
  academic council roles, and verified achievements.

  ✅ Non-transferable (Soulbound) — cryptographically bound to the holder
  ✅ Issuer-verified — only authorized college admins can mint
  ✅ AI Skill-Scout — reads your on-chain credentials to match internships
  ✅ Built with AlgoKit + Algorand Python (ARC-4)

  App ID: <YOUR_APP_ID>
  🔍 Verify on AlgoExplorer: <TESTNET_LINK>
  🌐 Live Demo: <VERCEL_URL>
  💻 GitHub: <GITHUB_URL>

  @RIFT - PWIOI #RIFT2026 #Algorand #AlgoKit #Web3 #SoulboundTokens
  #Blockchain #HackathonProject #OpenInnovation

SUBMISSION DEADLINE NOTES
──────────────────────────
• Selection window WAS: 19 Feb 2026, 6:00–8:00 PM
• Submit on RIFT website with:
  1. GitHub repo URL
  2. Live hosted URL
  3. Testnet App ID
  4. LinkedIn video URL
"""

if __name__ == "__main__":
    print(CHECKLIST)
