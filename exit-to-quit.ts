import type { ExtensionAPI } from "@mariozechner/pi-coding-agent";

export default function (pi: ExtensionAPI) {
  pi.registerCommand("exit", {
    description: "Alias for /quit",
    handler: async (_args, ctx) => {
      // Trigger the quit command
      // Since /quit is a built-in, and registerCommand handlers are executed,
      // I should check if there is an programmatic way.
      // Looking at the docs, there is ctx.shutdown()
      ctx.shutdown();
    },
  });
}
