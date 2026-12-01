'use strict';

const { expect } = require('chai');
const app = require('../../app.js');

describe('API handlers', function () {
    beforeEach(function () {
        process.env.TABLE_NAME = 'telemetry-test';
    });

    it('returns 405 for unsupported methods', async function () {
        const result = await app.lambda_handler({ httpMethod: 'PATCH' });
        expect(result.statusCode).to.equal(405);
    });

    it('returns 400 when a message key is incomplete', async function () {
        const result = await app.lambda_handler({
            httpMethod: 'GET',
            pathParameters: { date: '2024-01-01' },
            queryStringParameters: {},
        });
        expect(result.statusCode).to.equal(400);
        expect(JSON.parse(result.body).message).to.equal('date and time are required');
    });
});
