# IBM MQ MCP Server Implementation Comparison

This document compares the two IBM MQ MCP server implementations to help you choose the right one for your environment.

## Quick Comparison

| Feature | mqmcpserver (REST API) | mqpymcp (PyMQI) |
|---------|------------------------|-----------------|
| **Connection Method** | HTTP/HTTPS REST API | Direct MQ Client |
| **Dependencies** | httpx, mqweb server | pymqi, MQ client libraries |
| **Setup Complexity** | Medium | High |
| **Performance** | Good (HTTP overhead) | Excellent (native) |
| **Firewall Friendly** | ✅ Yes | ❌ Requires MQ ports |
| **SSL/TLS Support** | ✅ Built-in | ✅ Configurable |
| **Authentication** | Web-based | MQ native |
| **Platform Support** | Any with mqweb | Requires MQ client |

## Detailed Comparison

### Architecture

#### mqmcpserver (REST API)
```
Claude Code → MCP Server → HTTP/HTTPS → mqweb → Queue Manager
```
- Uses IBM MQ Administrative REST API
- Requires mqweb server to be running
- HTTP-based communication
- JSON request/response format

#### mqpymcp (PyMQI)
```
Claude Code → MCP Server → PyMQI → MQ Client Libraries → Queue Manager
```
- Direct connection to queue manager
- Uses IBM MQ native protocols
- Binary MQ message format
- PCF (Programmable Command Format) support

### Prerequisites & Dependencies

#### mqmcpserver
**Required Components:**
- IBM MQ Web Server (mqweb)
- HTTP client library (httpx)
- Network access to mqweb port (9443 default)

**Installation Steps:**
1. Start mqweb server
2. Configure web authentication
3. Install Python dependencies
4. Configure REST API endpoint

**Pros:**
- No MQ client libraries needed
- Works through standard HTTP ports
- Easy to deploy in containerized environments
- Cross-platform compatibility

**Cons:**
- Requires mqweb server setup and maintenance
- Additional layer of complexity
- Limited to REST API capabilities

#### mqpymcp
**Required Components:**
- IBM MQ Client libraries
- PyMQI Python package
- MQ client channel configuration
- Direct network access to MQ listener port

**Installation Steps:**
1. Install MQ client libraries
2. Configure environment variables
3. Set up MQ channels and authentication
4. Install PyMQI dependencies

**Pros:**
- Direct MQ connection (better performance)
- Full access to MQ APIs
- More comprehensive error handling
- Native MQ authentication

**Cons:**
- Complex installation process
- Platform-specific client libraries
- Requires MQ administration knowledge
- Network firewall considerations

### Performance Characteristics

#### mqmcpserver (REST API)
- **Latency**: Higher due to HTTP overhead and mqweb processing
- **Throughput**: Limited by REST API rate limits
- **Resource Usage**: Moderate (HTTP client + mqweb server)
- **Scalability**: Good (HTTP connection pooling)

**Performance Profile:**
```
Request → HTTP serialization → Network → mqweb → MQ API → Response
         ↑ JSON parsing      ↑ HTTP    ↑ REST   ↑ Native
```

#### mqpymcp (PyMQI)
- **Latency**: Lower with direct MQ connection
- **Throughput**: Higher with native MQ protocols
- **Resource Usage**: Lower (direct connection)
- **Scalability**: Excellent (MQ connection pooling)

**Performance Profile:**
```
Request → PyMQI → MQ Client Libraries → Queue Manager → Response
         ↑ Binary  ↑ Native protocols    ↑ Direct
```

### Security Considerations

#### mqmcpserver (REST API)
**Authentication Methods:**
- Basic HTTP authentication
- LDAP integration (through mqweb)
- Client certificates
- OAuth 2.0 (if configured)

**Security Features:**
```python
# SSL/TLS built into HTTP client
auth = httpx.BasicAuth(username=USER_NAME, password=PASSWORD)
async with httpx.AsyncClient(verify=False, auth=auth) as client:
```

**Security Considerations:**
- Uses standard web security practices
- Certificate management through mqweb
- Audit logging via mqweb logs
- CSRF protection built-in

#### mqpymcp (PyMQI)
**Authentication Methods:**
- MQ user authentication
- Channel authentication rules
- SSL/TLS client certificates
- Connection security exit points

**Security Features:**
```python
# SSL configuration
sco = pymqi.SCO()
sco.KeyRepository = '/path/to/ssl/keystore'
sco.CertificateLabel = 'client_cert'
```

**Security Considerations:**
- Native MQ security model
- Fine-grained channel permissions
- MQ audit logging
- Connection-level security

### Use Case Recommendations

#### Choose mqmcpserver (REST API) when:

**✅ Best for:**
- **Cloud deployments** where MQ client libraries are difficult to install
- **Containerized environments** with minimal base images
- **Web-based applications** already using REST APIs
- **Firewall-restricted environments** (only HTTP/HTTPS allowed)
- **Multi-platform deployments** without MQ client library dependencies
- **Simple monitoring and alerting** tasks

**Example Scenarios:**
- Kubernetes deployments
- Serverless functions
- Web dashboards
- Integration with web applications
- CI/CD pipeline monitoring

#### Choose mqpymcp (PyMQI) when:

**✅ Best for:**
- **High-performance applications** requiring low latency
- **Complex MQ operations** needing full API access
- **Local or on-premises deployments** with MQ expertise
- **Batch processing** with high message volumes
- **Advanced MQ features** not available via REST API
- **Direct integration** with existing MQ applications

**Example Scenarios:**
- Data processing pipelines
- MQ administration automation
- Performance-critical applications
- Legacy system integration
- Advanced queue management

### Migration Path

#### From mqmcpserver to mqpymcp:
1. Install MQ client libraries
2. Configure MQ channels and authentication
3. Update connection parameters
4. Test PyMQI connectivity
5. Switch MCP server configuration

#### From mqpymcp to mqmcpserver:
1. Set up mqweb server
2. Configure web authentication
3. Update REST API endpoints
4. Test HTTP connectivity
5. Switch MCP server configuration

### Monitoring and Troubleshooting

#### mqmcpserver Monitoring:
```bash
# Check mqweb server status
dspmqweb status

# Monitor mqweb logs
tail -f /var/mqm/web/installations/Installation1/servers/mqweb/logs/messages.log

# Test REST API connectivity
curl -k -u admin:password https://localhost:9443/ibmmq/rest/v3/admin/qmgr/
```

#### mqpymcp Monitoring:
```bash
# Check MQ client connectivity
echo "DISPLAY QMGR" | runmqsc QM1

# Monitor MQ error logs
tail -f /var/mqm/errors/AMQERR01.LOG

# Test PyMQI connection
python -c "import pymqi; print('PyMQI available')"
```

### Common Error Scenarios

#### mqmcpserver Issues:
| Error | Cause | Solution |
|-------|-------|----------|
| Connection refused | mqweb not running | Start mqweb server |
| 401 Unauthorized | Invalid credentials | Check user/password |
| SSL verification failed | Certificate issues | Configure SSL properly |
| 404 Not Found | Wrong URL/endpoint | Verify REST API URL |

#### mqpymcp Issues:
| Error | Cause | Solution |
|-------|-------|----------|
| libmqic_r.so not found | Missing MQ libraries | Install MQ client |
| MQRC_NOT_AUTHORIZED | Channel auth failure | Configure CHLAUTH |
| Connection timeout | Network/firewall | Check connectivity |
| PyMQI import error | Missing dependencies | Install PyMQI properly |

## Decision Matrix

Use this matrix to help choose the right implementation:

| Requirement | Weight | mqmcpserver Score | mqpymcp Score |
|-------------|--------|-------------------|---------------|
| **Ease of Setup** | High | 7/10 | 4/10 |
| **Performance** | Medium | 6/10 | 9/10 |
| **Firewall Friendly** | High | 10/10 | 3/10 |
| **MQ Feature Access** | Medium | 6/10 | 10/10 |
| **Maintenance Overhead** | High | 5/10 | 8/10 |
| **Platform Compatibility** | Medium | 9/10 | 6/10 |

**Scoring Guide:**
- 1-3: Poor
- 4-6: Fair
- 7-8: Good
- 9-10: Excellent

## Conclusion

Both implementations serve different needs:

- **mqmcpserver** is ideal for web-based environments, cloud deployments, and scenarios where ease of setup outweighs performance requirements.

- **mqpymcp** excels in high-performance scenarios, complex MQ operations, and environments where direct MQ access is preferred.

Consider your specific requirements, infrastructure constraints, and team expertise when making the choice. Both implementations can coexist in the same environment if needed.