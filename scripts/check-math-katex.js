// Helper for scripts/check-math.py: reads a JSON list of {tex, display} from stdin,
// typesets each one with the same KaTeX build the site serves (assets/katex/), and
// prints a JSON list of {i, error} for every formula KaTeX cannot render.
const path = require('path');
const katex = require(path.join(__dirname, '..', 'assets', 'katex', 'katex.min.js'));
let input = '';
process.stdin.on('data', d => { input += d; });
process.stdin.on('end', () => {
  const items = JSON.parse(input);
  const errors = [];
  items.forEach((it, i) => {
    try {
      katex.renderToString(it.tex, { displayMode: it.display, throwOnError: true, strict: 'ignore', trust: false });
    } catch (e) {
      errors.push({ i, error: String(e.message || e) });
    }
  });
  process.stdout.write(JSON.stringify(errors));
});
