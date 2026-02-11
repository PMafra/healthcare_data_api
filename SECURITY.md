# Security Policy

## Overview

This document outlines the security considerations, practices, and contact information for the Healthcare Data Processing API. Security is a top priority for this project, especially given the sensitive nature of healthcare data.

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Security Features

### Authentication & Authorization

- **JWT-based authentication** with access and refresh tokens
- **Password hashing** using bcrypt with secure salt rounds
- **Token expiration** and refresh mechanism
- **Protected endpoints** requiring valid authentication
- **Secure password requirements** (minimum length, complexity)

### Data Protection

- **Database encryption** at rest (PostgreSQL native encryption)
- **Connection security** via TLS/SSL for database connections (production)
- **Input validation** using Pydantic schemas
- **SQL injection prevention** via SQLAlchemy ORM parameterized queries
- **XSS protection** through proper output encoding

### API Security

- **CORS configuration** with restricted origins (production)
- **Rate limiting** (recommended for production)
- **Request size limits** to prevent DoS attacks
- **Secure headers** (X-Content-Type-Options, X-Frame-Options, etc.)

### Dependency Security

- **Regular dependency updates** via Dependabot
- **Vulnerability scanning** in CI/CD pipeline
- **Minimal dependency footprint** to reduce attack surface
- **Pinned dependencies** via `uv.lock` for reproducible builds

### Code Quality & Security

- **Pre-commit hooks** for code quality checks
- **Ruff linter** with security-focused rules
- **Automated testing** with 98% code coverage
- **CI/CD pipeline** with security checks

## OWASP Top 10 Alignment

This project aligns with the [OWASP Top 10 2021](https://owasp.org/Top10/) security risks:

### A01:2021 – Broken Access Control
- ✅ JWT-based authentication on all sensitive endpoints
- ✅ User-specific data access controls
- ✅ Proper authorization checks in all endpoints

### A02:2021 – Cryptographic Failures
- ✅ Bcrypt password hashing with secure salt rounds
- ✅ JWT tokens with strong secret keys
- ⚠️ **Production:** Enable TLS/SSL for all connections
- ⚠️ **Production:** Use environment-specific secrets

### A03:2021 – Injection
- ✅ SQLAlchemy ORM with parameterized queries
- ✅ Pydantic input validation
- ✅ No raw SQL queries without parameterization

### A04:2021 – Insecure Design
- ✅ Clean architecture with separation of concerns
- ✅ Service layer for business logic
- ✅ Comprehensive test coverage

### A05:2021 – Security Misconfiguration
- ✅ Secure default configurations
- ✅ Environment-based configuration
- ⚠️ **Production:** Change default secrets
- ⚠️ **Production:** Disable debug mode
- ⚠️ **Production:** Configure proper CORS origins

### A06:2021 – Vulnerable and Outdated Components
- ✅ Automated dependency updates via Dependabot
- ✅ Regular security audits
- ✅ Minimal dependency footprint

### A07:2021 – Identification and Authentication Failures
- ✅ Strong password requirements
- ✅ JWT token expiration
- ✅ Refresh token mechanism
- ⚠️ **Future:** Implement rate limiting on auth endpoints
- ⚠️ **Future:** Add multi-factor authentication (MFA)

### A08:2021 – Software and Data Integrity Failures
- ✅ Pinned dependencies via lockfile
- ✅ CI/CD pipeline with integrity checks
- ✅ Code review process via CODEOWNERS

### A09:2021 – Security Logging and Monitoring Failures
- ✅ Request/response logging with latency tracking
- ✅ Structured logging
- ⚠️ **Production:** Implement centralized logging
- ⚠️ **Production:** Add security event monitoring
- ⚠️ **Production:** Set up alerting for suspicious activity

### A10:2021 – Server-Side Request Forgery (SSRF)
- ✅ No user-controlled URLs or external requests
- ✅ Input validation on all external data

## Security Best Practices

### For Development

1. **Never commit secrets** to version control
   - Use `.env` files (gitignored)
   - Use environment variables
   - Rotate secrets regularly

2. **Keep dependencies updated**
   ```bash
   uv lock --upgrade
   uv sync
   ```

3. **Run security checks before committing**
   ```bash
   make ci-local
   ```

4. **Review code for security issues**
   - Check for hardcoded credentials
   - Validate input handling
   - Review authentication logic

### For Production Deployment

1. **Change all default secrets**
   - `JWT_SECRET`: Use a strong, randomly generated secret
   - Database passwords: Use strong, unique passwords
   - `OPENAI_API_KEY`: Secure API keys properly

2. **Enable HTTPS/TLS**
   - Use SSL certificates (Let's Encrypt, etc.)
   - Enforce HTTPS redirects
   - Enable HSTS headers

3. **Configure CORS properly**
   - Restrict allowed origins to your frontend domain
   - Don't use `*` for production

4. **Set up database security**
   - Enable SSL for database connections
   - Use connection pooling
   - Regular backups with encryption
   - Implement database access controls

5. **Implement rate limiting**
   - Protect authentication endpoints
   - Prevent brute force attacks
   - Limit API request rates

6. **Add security headers**
   ```python
   # Example security headers
   X-Content-Type-Options: nosniff
   X-Frame-Options: DENY
   X-XSS-Protection: 1; mode=block
   Strict-Transport-Security: max-age=31536000; includeSubDomains
   Content-Security-Policy: default-src 'self'
   ```

7. **Set up monitoring and alerting**
   - Log security events
   - Monitor for suspicious activity
   - Set up alerts for failed authentication attempts
   - Track API usage patterns

8. **Regular security audits**
   - Dependency vulnerability scans
   - Penetration testing
   - Code security reviews

## Known Limitations

### Current Development Setup

⚠️ **This is a development/demo setup and should NOT be used in production without the following changes:**

1. **Default secrets** are used in `.env.example` - MUST be changed for production
2. **No rate limiting** - Should be added for production
3. **No HTTPS** - Must be enabled for production
4. **CORS allows all origins** in development - Must be restricted for production
5. **No MFA** - Should be considered for production
6. **Basic logging** - Should be enhanced with centralized logging for production
7. **No WAF** - Consider adding a Web Application Firewall for production
8. **SQLite for tests** - Production should use PostgreSQL with proper security

## Reporting a Vulnerability

If you discover a security vulnerability in this project, please follow responsible disclosure practices:

### Contact Information

- **Primary Contact:** pedro-mafra (GitHub: @pedro-mafra)
- **Email:** [Your security email here]
- **Response Time:** We aim to respond within 48 hours

### What to Include

When reporting a vulnerability, please include:

1. **Description** of the vulnerability
2. **Steps to reproduce** the issue
3. **Potential impact** of the vulnerability
4. **Suggested fix** (if you have one)
5. **Your contact information** for follow-up

### What to Expect

1. **Acknowledgment** within 48 hours
2. **Initial assessment** within 1 week
3. **Regular updates** on progress
4. **Credit** in release notes (if desired)

### Please Do NOT

- Publicly disclose the vulnerability before we've had a chance to address it
- Exploit the vulnerability beyond what's necessary to demonstrate it
- Access, modify, or delete data that doesn't belong to you

## Security Checklist for Production

- [ ] Change all default secrets and passwords
- [ ] Enable HTTPS/TLS with valid certificates
- [ ] Configure CORS with specific allowed origins
- [ ] Set up rate limiting on all endpoints
- [ ] Enable database SSL connections
- [ ] Implement comprehensive logging and monitoring
- [ ] Set up automated backups with encryption
- [ ] Add security headers (HSTS, CSP, etc.)
- [ ] Implement WAF (Web Application Firewall)
- [ ] Set up intrusion detection/prevention
- [ ] Configure proper firewall rules
- [ ] Implement secrets management (Vault, AWS Secrets Manager, etc.)
- [ ] Set up automated security scanning
- [ ] Implement MFA for administrative access
- [ ] Regular security audits and penetration testing
- [ ] Incident response plan
- [ ] Data breach notification procedures
- [ ] GDPR/HIPAA compliance measures (if applicable)

## Compliance Considerations

### HIPAA (Health Insurance Portability and Accountability Act)

If deploying this API to handle Protected Health Information (PHI) in the United States:

- [ ] Implement Business Associate Agreements (BAAs)
- [ ] Enable audit logging for all PHI access
- [ ] Implement data encryption at rest and in transit
- [ ] Set up access controls and authentication
- [ ] Implement data backup and disaster recovery
- [ ] Conduct regular risk assessments
- [ ] Implement breach notification procedures
- [ ] Train staff on HIPAA compliance

### GDPR (General Data Protection Regulation)

If handling EU citizen data:

- [ ] Implement data subject rights (access, deletion, portability)
- [ ] Add consent management
- [ ] Implement data retention policies
- [ ] Add privacy by design and by default
- [ ] Conduct Data Protection Impact Assessments (DPIAs)
- [ ] Implement breach notification procedures
- [ ] Appoint a Data Protection Officer (if required)

## Resources

- [OWASP Top 10](https://owasp.org/Top10/)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [SQLAlchemy Security](https://docs.sqlalchemy.org/en/20/faq/security.html)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)

## License

This security policy is part of the Healthcare Data Processing API project.

---

**Last Updated:** February 11, 2026
**Version:** 1.0
