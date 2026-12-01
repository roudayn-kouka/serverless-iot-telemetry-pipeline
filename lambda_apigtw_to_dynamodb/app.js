'use strict';

const AWS = require('aws-sdk');
const docClient = new AWS.DynamoDB.DocumentClient();

exports.lambda_handler = (event) => {
    const method = event.httpMethod;
    if (method === 'GET' && event.pathParameters) return exports.getMessage(event);
    if (method === 'GET') return exports.getMessages(event);
    if (method === 'POST') return exports.postMessage(event);
    if (method === 'PUT') return exports.putMessage(event);
    if (method === 'DELETE') return exports.deleteMessage(event);
    return response(405, { message: 'Method not allowed' });
};

function response(statusCode, body) {
    return {
        statusCode,
        headers: { 'Content-Type': 'application/json' },
        body: body === undefined ? '' : JSON.stringify(body),
    };
}

function keyFromEvent(event) {
    const date = event.pathParameters && event.pathParameters.date;
    const time = event.queryStringParameters && event.queryStringParameters.time;
    if (!date || !time) throw new Error('date and time are required');
    return { date, time };
}

function tableName() {
    if (!process.env.TABLE_NAME) throw new Error('TABLE_NAME is not configured');
    return process.env.TABLE_NAME;
}

async function run(operation, event, buildParams) {
    try {
        return response(200, await docClient[operation](buildParams(event)).promise());
    } catch (error) {
        console.error(`${operation} failed`, error);
        const invalidRequest = error.message === 'date and time are required'
            || error.message === 'UpdateExpression and values are required';
        return response(invalidRequest ? 400 : 500,
            { message: invalidRequest ? error.message : 'Internal server error' });
    }
}

exports.getMessages = (event) => run('scan', event, () => ({ TableName: tableName() }));

exports.getMessage = (event) => run('get', event, () => ({
    TableName: tableName(), Key: keyFromEvent(event),
}));

exports.postMessage = async (event) => {
    try {
        const body = JSON.parse(event.body || '{}');
        if (!body || typeof body !== 'object' || !body.Item) return response(400, { message: 'Item is required' });
        await docClient.put({
            TableName: tableName(), Item: body.Item,
            ConditionExpression: 'attribute_not_exists(#date) AND attribute_not_exists(#time)',
            ExpressionAttributeNames: { '#date': 'date', '#time': 'time' },
        }).promise();
        return response(201, body.Item);
    } catch (error) {
        console.error('postMessage failed', error);
        return response(error.code === 'ConditionalCheckFailedException' ? 409 : 400,
            { message: error.code === 'ConditionalCheckFailedException' ? 'Message already exists' : 'Invalid request' });
    }
};

exports.putMessage = (event) => run('update', event, () => {
    const body = JSON.parse(event.body || '{}');
    if (!body.UpdateExpression || !body.ExpressionAttributeValues) throw new Error('UpdateExpression and values are required');
    return {
        TableName: tableName(), Key: keyFromEvent(event),
        UpdateExpression: body.UpdateExpression,
        ExpressionAttributeValues: body.ExpressionAttributeValues,
        ReturnValues: 'ALL_NEW',
    };
});

exports.deleteMessage = (event) => run('delete', event, () => ({
    TableName: tableName(), Key: keyFromEvent(event),
}));
