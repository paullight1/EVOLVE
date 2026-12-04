'use strict';

// Evolve development proxy. Keep the upstream /fineract-provider API namespace.
// Local Fineract uses a self-signed certificate. Production must use trusted TLS.
module.exports = {
  '/fineract-provider': {
    target: process.env.FINERACT_DEV_URL || 'https://localhost:8443',
    changeOrigin: true,
    secure: false
  }
};
