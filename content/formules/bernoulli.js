// Formules uit Bernoulli's vademecum; de delen staan in de map bernoulli.
module.exports = { boek: 'bernoulli', ...require('../../scripts/formule').boekdelen(__dirname + '/bernoulli') };
