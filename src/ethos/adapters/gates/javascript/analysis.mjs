import { readFileSync } from "node:fs";
import { createRequire } from "node:module";

const require = createRequire(process.argv[2]);
const { ESLint } = require("eslint");
const { configs } = require("@eslint/js");
const globals = require("globals");
const entries = JSON.parse(readFileSync(0, "utf8"));
const reports = [];
const engines = new Map();
for (const { path, source, sourceType, environments } of entries) {
  const engine = [sourceType, ...environments].join(":");
  if (!engines.has(engine))
    engines.set(
      engine,
      new ESLint({
        overrideConfigFile: true,
        ignore: false,
        allowInlineConfig: false,
        overrideConfig: [
          {
            files: ["**/*"],
            languageOptions: {
              ecmaVersion: "latest",
              sourceType,
              globals: Object.assign(
                {},
                sourceType === "commonjs" ? globals.node : globals.nodeBuiltin,
                ...environments.map((name) => globals[name]),
              ),
            },
            rules: configs.recommended.rules,
          },
        ],
      }),
    );
  reports.push(...(await engines.get(engine).lintText(source, { filePath: path })));
}
process.stdout.write(JSON.stringify(reports, null, 2) + "\n");
process.exitCode = reports.some(({ errorCount, warningCount }) => errorCount || warningCount)
  ? 1
  : 0;
