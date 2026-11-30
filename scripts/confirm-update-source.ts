import { approvedCheckState, planDeskUpdate } from "../src/lib/shorts/self-update";

async function main() {
  const plan = await planDeskUpdate(process.cwd(), approvedCheckState);
  console.log(plan.message);
  const fatal = plan.action === "blocked" && (plan.message.includes("not the Shorts Desk") || plan.message.includes("Another project") || plan.message.includes("saved token"));
  if (fatal) {
    process.exitCode = 1;
    return;
  }
  if (plan.action === "wait" && (plan.message.includes("could not be reached") || plan.message.includes("sign-in"))) {
    console.log("Sign in to GitHub once on this laptop so later updates can download. Do not paste a token into chat.");
    console.log("  gh auth login");
  }
}

main().catch(() => {
  console.error("The Shorts Desk update check stopped.");
  process.exitCode = 1;
});
