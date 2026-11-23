// R.E.Q. + C.H.E.X. for pi (and Oh My Pi through its pi-compat layer).
// Before each agent run it adds a message for the model: the G.I.S.T. on the first run of a session, the per-prompt
// block after that. All logic lives in scripts/reqchex.py; install.py writes that path into REQCHEX below.
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent"
import { execFile } from "node:child_process"

const REQCHEX = "__REQCHEX_PATH__"
const ENV = __REQCHEX_ENV__

function run(args: string[], stdin: string): Promise<string> {
  return new Promise((resolve) => {
    const child = execFile("python3", [REQCHEX, ...args], { timeout: 8000, env: { ...process.env, ...ENV } },
      (_err, stdout) => resolve((stdout || "").trim()))
    child.stdin?.end(stdin)
  })
}

export default function (pi: ExtensionAPI) {
  let first = true
  pi.on("session_start", async () => { first = true })
  pi.on("before_agent_start", async (event) => {
    const input = JSON.stringify({ cwd: process.cwd(), session_id: "pi", prompt: event.prompt })
    const text = await run(first ? ["--gist"] : [], input)
    first = false
    if (!text) return
    return { message: { customType: "req-chex", content: text, display: false } }
  })
}
