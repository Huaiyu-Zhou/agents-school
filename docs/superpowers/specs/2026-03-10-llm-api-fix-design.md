# LLM API Connectivity Fix Design Specification (Historical)

**Date:** March 10, 2026  
**Updated:** March 14, 2026  
**Project:** AI一中 (AI Yizhong) - Chinese High School Simulation  
**Author:** AI Assistant  
**Status:** LLM API issues resolved ✅  
**Note:** DeepSeek API now working. Current issues are with embedding model caching and vector store operations.

## Problem Statement

The AI Yizhong simulation is experiencing persistent LLM API connectivity issues, preventing the Chinese high-school student simulation from running. The console shows repeated "ChatGPT ERROR" and "LLM API ERROR" messages despite what appears to be correct API configuration.

### Symptoms
- Simulation fails during LLM API calls
- "ChatGPT ERROR" messages in console output
- "LLM API ERROR" indicating connectivity failures
- API key configured but potential validity issues
- DeepSeek API endpoint may be misconfigured

### Impact
- Simulation cannot proceed beyond initial steps
- Chinese prompt generation fails
- All 11 personas (10 students + 1 teacher) affected
- Project progress blocked on core LLM functionality

## Root Cause Analysis

### Primary Suspects (Order of Investigation)

1. **API Key Validity**
   - DeepSeek API key may be expired, invalid, or insufficient balance
   - Key format: `sk-08c9d2055c574b4f9964cd711f050fda` in `utils.py`
   - Need to verify key status via billing/balance endpoint

2. **API Endpoint Configuration**
   - Current endpoint: `https://api.deepseek.com` in `gpt_structure.py`
   - Potential correct endpoint: `https://api.deepseek.com/v1`
   - OpenAI client compatibility with DeepSeek API structure

3. **Network/Connectivity Issues**
   - Firewall or proxy blocking API calls
   - DNS resolution problems
   - Timeout settings too aggressive

4. **Rate Limits and Quotas**
   - API usage may exceed rate limits
   - Insufficient quota/balance for requests
   - Concurrent request limitations

## Proposed Solution

### Three-Phase Implementation Approach

**Phase 1: Diagnostic Testing**
- Direct API connectivity tests using `curl`
- API key validation and balance checking
- Multiple endpoint variation testing
- Network connectivity verification

**Phase 2: Configuration Updates**
- Update client configuration based on test results
- Implement enhanced error handling
- Add fallback mechanisms
- Enable debug logging for future diagnosis

**Phase 3: Verification and Testing**
- Test minimal simulation (single step)
- Create comprehensive unit tests
- Update documentation
- Final verification with extended simulation

### Recommended Implementation Order

1. **Start with simplest diagnostics** - Direct API calls bypassing client
2. **Test multiple configurations** - Different endpoints, timeouts
3. **Implement fixes incrementally** - One change at a time, test each
4. **Add fallback mechanisms** - Graceful degradation if primary fails
5. **Document everything** - For future maintenance and troubleshooting

## Detailed Design

### Phase 1: Diagnostic Testing Components

#### 1.1 Direct API Test Script
```python
# scripts/test_api_connectivity.py
- Direct curl-based API testing
- Bypass Python client for isolation
- Test multiple endpoint variations
- Capture and analyze response codes
```

#### 1.2 API Key Validation Script
```python
# scripts/check_deepseek_balance.py
- Check API key validity via billing endpoint
- Detect insufficient balance or expired keys
- Provide clear status messages
```

#### 1.3 Endpoint Variation Testing
```python
# scripts/test_endpoints.py
- Test all potential DeepSeek endpoints:
  - `https://api.deepseek.com`
  - `https://api.deepseek.com/v1`
  - `https://api.deepseek.com/chat/completions`
- Identify which endpoint works
```

### Phase 2: Configuration Updates

#### 2.1 Client Configuration (`gpt_structure.py:26-33`)
```python
# Current configuration to verify/update
client = OpenAI(
    api_key=openai_api_key,
    base_url="https://api.deepseek.com",  # May need /v1 suffix
    timeout=60.0
)
```

#### 2.2 Error Handling Enhancement (`gpt_structure.py:370-395`)
```python
# Enhanced error detection for fallback
error_str = str(e).lower()
if "402" in error_str or "insufficient balance" in error_str or "quota" in error_str:
    # Trigger fallback to alternative provider
```

#### 2.3 Fallback Mechanism
- Primary: DeepSeek API
- Fallback: OpenAI API (different key)
- Graceful degradation with clear logging

### Phase 3: Verification Components

#### 3.1 Minimal Simulation Test
- Run `run_text.py` for single step
- Verify no LLM API errors
- Check Chinese prompt generation

#### 3.2 Unit Test Suite
```python
# tests/test_api_connectivity.py
- API key presence validation
- Module import tests
- Configuration validation tests
```

#### 3.3 Integration Tests
- Test full prompt generation pipeline
- Verify Chinese character handling
- Test multiple personas concurrently

## Testing Strategy

### Direct API Tests
- **Tool**: `curl` commands for isolation
- **Metrics**: Response time, status codes, error messages
- **Success Criteria**: 200 OK with valid JSON response

### Client Integration Tests
- **Tool**: Python OpenAI client
- **Metrics**: Successful chat completion, error rate
- **Success Criteria**: Valid response from `deepseek-chat` model

### Simulation Tests
- **Tool**: `run_text.py` simulation script
- **Metrics**: Steps completed without LLM errors
- **Success Criteria**: Full Chinese prompt generation

### Unit Tests
- **Tool**: `pytest` framework
- **Metrics**: Test pass rate, coverage
- **Success Criteria**: All tests pass

## Alternative Approaches Considered

### 1. Switch to OpenAI API Directly
- **Pros**: More reliable, better documentation
- **Cons**: Higher cost, not Chinese-optimized
- **Decision**: Keep as fallback only

### 2. Local LLM Deployment
- **Pros**: No API costs, complete control
- **Cons**: GPU requirements, setup complexity
- **Decision**: Reject due to resource constraints

### 3. API Service Rotation
- **Pros**: Redundancy, failover capability
- **Cons**: Complexity, multiple configurations
- **Decision**: Implement simple primary/fallback only

### 4. Manual API Testing First
- **Pros**: Clear diagnosis, no code changes initially
- **Cons**: Manual process, slower
- **Decision**: **RECOMMENDED** - Start with manual tests via scripts

## Risk Assessment

### Technical Risks
1. **API Service Changes** - DeepSeek may change endpoints/requirements
   - **Mitigation**: Regular monitoring, flexible configuration

2. **Cost Overruns** - API usage may exceed budget
   - **Mitigation**: Usage monitoring, rate limiting

3. **Configuration Drift** - Multiple environments may diverge
   - **Mitigation**: Centralized configuration, documentation

### Project Risks
1. **Extended Downtime** - If API issues persist
   - **Mitigation**: Fallback mechanisms, quick rollback options

2. **Data Loss** - Simulation state may be corrupted
   - **Mitigation**: Regular backups, state validation

## Success Criteria

### Primary Success Criteria
1. ✓ Direct API tests succeed (200 OK responses)
2. ✓ Simulation runs without LLM API errors
3. ✓ Chinese prompts generate correctly
4. ✓ All 11 personas can complete schedule generation

### Secondary Success Criteria
1. ✓ Fallback mechanism tested and working
2. ✓ Unit tests pass with >90% coverage
3. ✓ Documentation updated and accurate
4. ✓ Performance acceptable (<5s response time)

## Implementation Timeline

### Day 1: Diagnostics and Initial Fixes
- Task 1: Create documentation structure
- Task 2: Create test scripts directory
- Task 3: Test current API configuration

### Day 2: Configuration Updates
- Task 4: Diagnose API issues
- Task 5: Test OpenAI fallback

### Day 3: Verification and Testing
- Task 6: Test minimal simulation
- Task 7: Create unit tests
- Task 8: Update documentation
- Task 9: Final verification

## Dependencies

### External Dependencies
- DeepSeek API service availability
- Internet connectivity
- Valid API keys (DeepSeek + OpenAI fallback)

### Internal Dependencies
- Python 3.9+ environment
- OpenAI Python client (0.27.0+)
- Existing codebase structure
- Prompt template translations

## Monitoring and Maintenance

### Post-Implementation Monitoring
1. **API Success Rate** - Track percentage of successful calls
2. **Response Times** - Monitor for degradation
3. **Error Patterns** - Log and analyze failures
4. **Cost Tracking** - Monitor API usage costs

### Maintenance Procedures
1. **Monthly** - API key validation
2. **Quarterly** - Endpoint compatibility testing
3. **As needed** - Update for API changes
4. **Emergency** - Fallback activation procedures

## Rollback Plan

### If Fixes Cause Regression
1. **Immediate** - Revert configuration changes
2. **Diagnostic** - Enable debug logging
3. **Analysis** - Compare pre/post behavior
4. **Revised Plan** - Create new approach based on findings

### Backup Procedures
- Keep original configuration files backed up
- Document all changes for reversibility
- Test rollback procedure before implementation

## Conclusion

The recommended approach starts with comprehensive diagnostic testing to identify the exact root cause, followed by targeted configuration updates and thorough verification. This incremental approach minimizes risk while ensuring the core simulation functionality is restored.

The design prioritizes:
1. **Accuracy** - Proper diagnosis before implementation
2. **Reliability** - Fallback mechanisms for resilience
3. **Maintainability** - Clean code and documentation
4. **Performance** - Acceptable response times

Approval to proceed with Phase 1 implementation granted on March 10, 2026.