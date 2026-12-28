// Formulas in library families. Deliberately small: no program code, no access
// to anything but the names that the caller provides.
const TOKEN = /\s*(?:(\d+(?:\.\d+)?|\.\d+)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|==|!=|[-+*/()<>,])|'([^']*)')/y;

const FUNCTIONS = {
  min: { least: 1, run: (...v) => Math.min(...v) },
  max: { least: 1, run: (...v) => Math.max(...v) },
  round: { least: 1, most: 2, run: (v, digits = 0) => Math.round(v * 10 ** digits) / 10 ** digits },
  sqrt: { least: 1, most: 1, run: (v) => Math.sqrt(v) },
  // Angles are in degrees, as everywhere in the library.
  sin: { least: 1, most: 1, run: (v) => Math.sin((v * Math.PI) / 180) },
  cos: { least: 1, most: 1, run: (v) => Math.cos((v * Math.PI) / 180) },
  tan: { least: 1, most: 1, run: (v) => Math.tan((v * Math.PI) / 180) },
};
const CONSTANTS = { pi: Math.PI, true: true, false: false };
const has = (object, key) => Object.prototype.hasOwnProperty.call(object, key);

function tokenize(text) {
  const tokens = [];
  const source = String(text).trimEnd();
  let at = 0;
  while (at < source.length) {
    TOKEN.lastIndex = at;
    const match = TOKEN.exec(source);
    if (!match) throw new Error(`Formula "${text}": unexpected character at position ${at + 1}`);
    at = TOKEN.lastIndex;
    if (match[1] !== undefined) tokens.push({ kind: 'number', value: Number(match[1]) });
    else if (match[2] !== undefined) tokens.push({ kind: 'name', value: match[2] });
    else if (match[3] !== undefined) tokens.push({ kind: 'symbol', value: match[3] });
    // Text between quotes, to compare a choice with: shape == 'round'.
    else tokens.push({ kind: 'text', value: match[4] });
  }
  return tokens;
}

function parse(text) {
  const tokens = tokenize(text);
  let index = 0;
  const fail = (message) => { throw new Error(`Formula "${text}": ${message}`); };
  const take = (...symbols) => {
    const token = tokens[index];
    if (token?.kind === 'symbol' && symbols.includes(token.value)) { index += 1; return token.value; }
    return null;
  };
  const expect = (symbol) => { if (!take(symbol)) fail(`expected "${symbol}"`); };
  const binary = (next, ...symbols) => () => {
    let left = next();
    for (let op = take(...symbols); op; op = take(...symbols)) left = { op, left, right: next() };
    return left;
  };
  function primary() {
    if (take('(')) { const inner = compare(); expect(')'); return inner; }
    const token = tokens[index];
    if (!token || token.kind === 'symbol') fail(token ? `unexpected "${token.value}"` : 'ends too early');
    index += 1;
    if (token.kind === 'number') return { number: token.value };
    if (token.kind === 'text') return { text: token.value };
    if (!take('(')) return { name: token.value };
    const args = [compare()];
    while (take(',')) args.push(compare());
    expect(')');
    if (token.value === 'if') {
      if (args.length !== 3) fail('if needs three arguments');
    } else {
      const known = has(FUNCTIONS, token.value) ? FUNCTIONS[token.value] : fail(`unknown function "${token.value}"`);
      if (args.length < known.least || args.length > (known.most ?? Infinity)) fail(`wrong number of arguments for ${token.value}`);
    }
    return { call: token.value, args };
  }
  const unary = () => (take('-') ? { negate: unary() } : primary());
  const product = binary(unary, '*', '/');
  const sum = binary(product, '+', '-');
  function compare() {
    const left = sum();
    const op = take('<=', '>=', '==', '!=', '<', '>');
    return op ? { op, left, right: sum() } : left;
  }
  const tree = compare();
  if (index < tokens.length) fail(`unexpected "${tokens[index].value}"`);
  return tree;
}

/** Evaluate a formula. `lookup(name)` returns a value or undefined. */
export function evaluate(text, lookup = () => undefined) {
  const fail = (message) => { throw new Error(`Formula "${text}": ${message}`); };
  const number = (value) => (typeof value === 'number' && Number.isFinite(value) ? value : fail('needs a finite number'));
  const run = (node) => {
    if ('number' in node) return node.number;
    if ('text' in node) return node.text;
    if ('name' in node) {
      if (has(CONSTANTS, node.name)) return CONSTANTS[node.name];
      const value = lookup(node.name);
      return value === undefined ? fail(`unknown name "${node.name}"`) : value;
    }
    if ('negate' in node) return -number(run(node.negate));
    if (node.call === 'if') {
      const condition = run(node.args[0]);
      if (typeof condition !== 'boolean') fail('if needs a condition');
      return run(node.args[condition ? 1 : 2]);
    }
    if (node.call) return number(FUNCTIONS[node.call].run(...node.args.map((arg) => number(run(arg)))));
    const left = run(node.left);
    const right = run(node.right);
    if (node.op === '==') return left === right;
    if (node.op === '!=') return left !== right;
    number(left);
    number(right);
    switch (node.op) {
      case '+': return number(left + right);
      case '-': return number(left - right);
      case '*': return number(left * right);
      case '/': return right === 0 ? fail('division by zero') : number(left / right);
      case '<': return left < right;
      case '>': return left > right;
      case '<=': return left <= right;
      default: return left >= right;
    }
  };
  return run(parse(text));
}

/** Names that a formula reads. Also checks the syntax. */
export function references(text) {
  const names = new Set();
  const walk = (node) => {
    if (node.name && !has(CONSTANTS, node.name)) names.add(node.name);
    for (const child of [node.negate, node.left, node.right, ...(node.args ?? [])]) if (child) walk(child);
  };
  walk(parse(text));
  return [...names];
}
