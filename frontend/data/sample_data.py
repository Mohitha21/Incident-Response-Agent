SAMPLE_INCIDENTS = [
    {
        "id": "INC-48291",
        "title": "Payment API elevated response times",
        "category": "Application",
        "severity": "High",
        "status": "Investigating",
        "reported_at": "2026-12-19 08:42",
        "description": "Payment requests are taking longer than usual and some are timing out.",
        "error_logs": "upstream request timeout after 30000ms",
        "system": "payments-api / production",
        "root_cause": "Connection pool saturation",
        "resolution": "Investigation in progress",
    },
    {
        "id": "INC-48287",
        "title": "Primary database replication lag",
        "category": "Database",
        "severity": "Critical",
        "status": "Open",
        "reported_at": "2026-12-19 07:15",
        "description": "Read replicas are several minutes behind the primary database.",
        "error_logs": "replication_lag_seconds=412",
        "system": "customer-db / production",
        "root_cause": "Pending investigation",
        "resolution": "—",
    },
    {
        "id": "INC-48273",
        "title": "Intermittent VPN connectivity",
        "category": "Network",
        "severity": "Medium",
        "status": "Resolved",
        "reported_at": "2026-12-18 16:30",
        "description": "Remote employees experienced short VPN disconnects.",
        "error_logs": "IKE negotiation retry limit exceeded",
        "system": "corporate-vpn",
        "root_cause": "Gateway packet loss during a network change",
        "resolution": "Rolled back the affected route and verified stable tunnels.",
    },
    {
        "id": "INC-48261",
        "title": "Production worker node out of disk space",
        "category": "Server",
        "severity": "High",
        "status": "Resolved",
        "reported_at": "2026-12-18 13:06",
        "description": "Background jobs stopped running on one production worker.",
        "error_logs": "no space left on device",
        "system": "worker-pool-03",
        "root_cause": "Unrotated application logs filled the data volume",
        "resolution": "Reclaimed disk space and enabled log rotation.",
    },
    {
        "id": "INC-48245",
        "title": "Suspicious sign-in attempts detected",
        "category": "Security",
        "severity": "Critical",
        "status": "Investigating",
        "reported_at": "2026-12-18 10:54",
        "description": "A burst of failed sign-ins was detected for several accounts.",
        "error_logs": "multiple failed authentication attempts from unfamiliar IPs",
        "system": "identity-provider",
        "root_cause": "Pending investigation",
        "resolution": "—",
    },
    {
        "id": "INC-48230",
        "title": "Build agent hardware warning",
        "category": "Hardware",
        "severity": "Low",
        "status": "Resolved",
        "reported_at": "2026-12-17 18:20",
        "description": "A build agent reported an intermittent fan speed warning.",
        "error_logs": "FAN_RPM below expected threshold",
        "system": "build-agent-12",
        "root_cause": "Cooling fan nearing end of service life",
        "resolution": "Replaced the fan and confirmed normal temperatures.",
    },
    {
        "id": "INC-48214",
        "title": "Customer portal login failures",
        "category": "Application",
        "severity": "Medium",
        "status": "Resolved",
        "reported_at": "2026-12-17 14:02",
        "description": "Some users could not complete the login flow.",
        "error_logs": "token validation failed: key not found",
        "system": "customer-portal",
        "root_cause": "Signing key rotation was not synchronized across instances",
        "resolution": "Synchronized signing keys and restarted affected instances.",
    },
]

SAMPLE_ANALYSIS = {
    "incident_id": "INC-48291",
    "incident_title": "Payment API elevated response times",
    "summary": (
        "The payments API is experiencing elevated latency, with a subset of requests "
        "timing out. The issue is affecting production payment processing."
    ),
    "root_cause": (
        "The application connection pool may be saturated, causing requests to wait "
        "for an available database connection."
    ),
    "possible_reasons": [
        "A recent increase in request volume exceeded the configured pool capacity.",
        "Slow database queries are holding connections for longer than expected.",
        "A downstream dependency is delaying request completion.",
    ],
    "troubleshooting_steps": [
        "Compare current request volume and pool utilization with baseline levels.",
        "Inspect database query latency and identify long-running transactions.",
        "Review recent deployments and dependency health for correlated changes.",
    ],
    "recommended_solution": (
        "Confirm pool saturation using service metrics, then address slow queries or "
        "traffic spikes before adjusting pool limits. Monitor latency after each change."
    ),
    "confidence_score": 0.87,
}

SAMPLE_SIMILAR_INCIDENTS = [
    {
        "title": "Order service connection pool exhaustion",
        "description": "Order submissions timed out during a traffic increase.",
        "root_cause": "Database connection pool reached its configured limit.",
        "successful_solution": "Resolved slow queries and tuned pool capacity with load-test validation.",
        "similarity_score": 0.94,
    },
    {
        "title": "Checkout latency after deployment",
        "description": "Checkout response times increased after a service release.",
        "root_cause": "A new synchronous lookup added extra database round trips.",
        "successful_solution": "Reverted the release, then shipped a batched lookup implementation.",
        "similarity_score": 0.81,
    },
    {
        "title": "Payment worker backlog",
        "description": "Payment jobs accumulated while workers waited on a dependency.",
        "root_cause": "A downstream provider response delay exhausted worker concurrency.",
        "successful_solution": "Added bounded retries and restored normal worker capacity.",
        "similarity_score": 0.73,
    },
]

SAMPLE_RECOMMENDATIONS = {
    "steps": [
        {
            "title": "Establish impact and scope",
            "description": "Confirm affected services, users, regions, and the time the issue began.",
        },
        {
            "title": "Check service health signals",
            "description": "Review logs, metrics, traces, and dependency health for correlated changes.",
        },
        {
            "title": "Identify recent changes",
            "description": "Compare the incident start time with deployments, configuration, and infrastructure changes.",
        },
        {
            "title": "Apply the safest mitigation",
            "description": "Prefer a reversible action, document it, and verify impact with service metrics.",
        },
        {
            "title": "Validate recovery and communicate",
            "description": "Confirm service levels have recovered, update stakeholders, and record the resolution.",
        },
    ],
    "actions": [
        "Assign an incident owner and keep a timestamped action log.",
        "Use dashboards and logs to verify every mitigation.",
        "Escalate to the owning service team when the dependency is unclear.",
    ],
    "preventive_measures": [
        "Add alerts for early indicators such as latency, saturation, and error-rate changes.",
        "Review capacity limits and runbooks after service or traffic changes.",
        "Track corrective actions to completion after incident review.",
    ],
    "best_practices": [
        "Make one controlled change at a time and record the result.",
        "Keep customer impact updates clear, timely, and factual.",
        "Capture root cause and resolution details while context is fresh.",
    ],
}
