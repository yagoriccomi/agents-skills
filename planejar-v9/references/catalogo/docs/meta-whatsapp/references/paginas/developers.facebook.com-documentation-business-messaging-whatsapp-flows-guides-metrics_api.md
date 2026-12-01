<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/metrics_api -->
WhatsApp Flows

Was this helpful?

# Metrics API

Updated: Jun 16, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/metrics_api.md)

Metrics API will be deprecated on **30th of April 2026**

The Metrics API enables you to query system metrics related to flows. Essentially, these metrics allow you to track the performance of the endpoint that the flow uses to send requests. The metrics include the number of requests sent to an endpoint, the number of errors, the distribution of request latency, error rate, and endpoint availability.

There is a threshold for the minimum number of requests within a flow. The rule is as follows: if a flow generated fewer than 250 requests, an exception will be thrown, indicating that there is not enough data. Once this threshold is reached, the data will be returned in the usual manner.

Flow metrics are still being developed and may change as we improve our methodologies. Use these metrics for directional guidance, but use caution when using them for historical comparisons or strategic planning.

## Available flow metrics

All metrics are not real time. In some cases it may take a couple of hours for metric events to be ingested and become available for querying.

Every metric has a unique name which acts as a metric identifier and an associated data object.

| Metric Name | Metric Data Object |
| --- | --- |
| `ENDPOINT_REQUEST_COUNT`<br>Flow endpoint request count. | Endpoint request count for a given period of time. Single value.<br>Example:<br>```<br>[<br>  {<br>    "key": "value",<br>    "value": 315<br>  }<br>]<br>```<br>In this example there are 15 endpoint requests. |
| `ENDPOINT_REQUEST_ERROR`<br>Flow endpoint errors. | Endpoint request errors aggregated by error types:<br>- `timeout_error` — Endpoint request exceeded the request time limit.<br>  <br>- `unexpected_http_status_code` — Endpoint request has failed. Received error http response code.<br>  <br>- `cannot_be_served` — Endpoint request has not been executed because the flow can not be served.<br>  <br>- `no_http_response_error` — Endpoint request has failed. Internal error.<br>  <br>Example:<br>```<br>[<br>  {<br>    "key": "timeout_error",<br>    "value": 5<br>  },<br>  {<br>    "key": "unexpected_http_status_code",<br>    "value": 10<br>  }<br>]<br>```<br>In this example there are 15 endpoint requests. 5 of which failed with `timeout_error` and 10 with `unexpected_http_status_code` errors. |
| `ENDPOINT_REQUEST_ERROR_RATE`<br>Flow endpoint request error rate. | Ratio between endpoint request errors and endpoint request count for a given period of time. Single value.<br>Example:<br>```<br>[<br>  {<br>    "key": "value",<br>    "value": 0.24<br>  }<br>]<br>```<br>In this example there is a ratio of 0.24, which means that 24% of the endpoint requests have failed. |
| `ENDPOINT_REQUEST_LATENCY_SECONDS_CEIL`<br>Flow endpoint latency in seconds. | Endpoint request latencies grouped into 10 categories, each representing value in seconds. The last category is for request latency of 10+ seconds.<br>The time is rounded up to the nearest second. For example, if a request takes 1.1 seconds, it falls into the 2nd category, representing latency of 2 seconds.<br>Example:<br>```<br>[<br>  {<br>    "key": "1",<br>    "value": 410<br>  },<br>  {<br>    "key": "3",<br>    "value": 61<br>  },<br>  {<br>    "key": "10",<br>    "value": 2<br>  },<br>  {<br>    "key": "10+",<br>    "value": 33<br>  }<br>]<br>```<br>In this example, there are a total of 16 endpoint requests:<br>- 410 requests executed with latency less than 1 second;<br>- 61 requests executed with latency between 2 and 3 seconds;<br>- 2 requests executed with latency between 9 and 10 seconds;<br>- 33 requests executed with latency more than 10 seconds. |
| `ENDPOINT_AVAILABILITY`<br>Flow endpoint request error rate. | A periodic availability check runs for a flow endpoint starting from `data_api_version` 3.0. This metric records results of this check for a given period of time.<br>Example:<br>```<br>[<br>  {<br>    "key": "succeeded",<br>    "value": 10<br>  },<br>  {<br>    "key": "failed",<br>    "value": 5<br>  }<br>]<br>```<br>In this example there are 15 availability check results for a given period of time. 10 times the check has succeeded and 5 times failed. |

## Variables required for API calls

The following variables are required in these API calls.

| Key | Value |
| --- | --- |
| Base-URL | https://graph.facebook.com/v16.0 |
| User-Access-Token | This can be retrieved by copying the _Temporary access token_ from your app which expires in 24 hours.<br>Alternatively, you can generate a [System User Access Token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens). |
| Flow-ID | ID of the flow you want to get metrics for. |

## API endpoints

### Querying metric data points

This endpoint allows you to retrieve a particular metric data points for a specified time period and granularity.

**Sample Request**

```
curl '{Base-URL}/{Flow-ID}?fields=metric.name(ENDPOINT_REQUEST_ERROR).granularity(day).since(2024-01-28).until(2024-01-30)'
--header 'Authorization: Bearer {ACCESS-TOKEN}'
```

| Parameter | Description | Required |
| --- | --- | --- |
| `name` _string_ | Metric name. See [available metrics](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/metrics_api/#available_metrics). | ✓ |
| `granularity` _string_ | Time granularity, value being one of:<br>- `DAY` \- values are segmented by days<br>- `HOUR` \- values are segmented by hours<br>- `LIFETIME` \- values for the entire period | ✓ |
| `since` _string: YYYY-MM-DD_ | Start of the time period. If not specified, the oldest allowed date will be used.<br>Oldest allowed date depends on the specified time granularity:<br>- `DAY` \- 90 days from the current date<br>- `HOUR` \- 30 days from the current date |  |
| `until` _string: YYYY-MM-DD_ | End of the time period. If not specified, the current date will be used. |  |

**Sample Response**

```
{
  "id": "<Flow-ID>",
  "metric": {
    "granularity": "DAY",
    "name": "ENDPOINT_REQUEST_ERROR",
    "data_points": [\
      {\
        "timestamp": "2024-01-28T08:00:00+0000",\
        "data": [\
          {\
            "key": "timeout_error",\
             "value": 5\
          }\
        ]\
      },\
      {\
        "timestamp": "2024-01-29T08:00:00+0000",\
        "data": [\
          {\
            "key": "unexpected_http_status_code",\
            "value": 12\
          }\
        ]\
      }\
    ]
  }
}
```

| Field | Description |
| --- | --- |
| `id` _string_ | The unique ID of the flow. |
| `metric` _object_ | Metric response object. |
| `metric.granularity` _string_ | Requested time granularity. |
| `metric.name` _string_ | Requested metric name. |
| `metric.data_points` _array of objects_ | A list of metric data points. |
| `metric.data_points.timestamp` _string: datetime in ISO 8601 format_ | Timestamp of the beginning of the data point interval. |
| `metric.data_points.data` _array of key-value objects_ | Metric specific data object. See [available metrics](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/metrics_api/#available_metrics) for details. |

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *