import { approvedCheckState, planDeskUpdate } from "../src/lib/shorts/self-update";

async function main() {
  const plan = await planDeskUpdate(process.cwd(), approvedCheckState);
  console.log(plan.message);
  const fatal = plan.action === "blocked" && (plan.message.includes("not the Shorts Desk") || plan.message.includes("Another project") || plan.message.includes("saved token"));
  if (fatal) {
    process.exitCode = 1;
    return;
  }
  if (plan.action === "wait" && plan.message.includes("could not be reached")) {
    console.log("The public Shorts Desk repository could not be read. The current files were left in place.");
  }
}

main().catch(() => {
  console.error("The Shorts Desk update check stopped.");
  process.exitCode = 1;
});
