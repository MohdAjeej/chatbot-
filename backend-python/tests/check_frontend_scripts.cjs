const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const projectRoot = path.resolve(__dirname, "..", "..");
const widgetPath = path.join(projectRoot, "widget", "chat-widget.js");
new vm.Script(fs.readFileSync(widgetPath, "utf8"), { filename: widgetPath });

const testPagePath = path.join(projectRoot, "test-chatbot.html");
const html = fs.readFileSync(testPagePath, "utf8");
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/i);
if (!scriptMatch) throw new Error("No inline script found in test-chatbot.html");
new vm.Script(scriptMatch[1], { filename: testPagePath });

console.log("Standalone widget and test page JavaScript syntax: PASS");
