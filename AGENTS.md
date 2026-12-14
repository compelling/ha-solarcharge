# Agent Guide

**For comprehensive development information, see [DEVELOPMENT.md](/DEVELOPMENT.md)**

## Critical Instructions for Agents

- **Git workflow**: Never create git commits; the user handles all commits
- **Runtime environment**: The plugin runs on a Raspberry Pi, not locally
- **Inspecting runtime state**: Never search the local filesystem for Home Assistant config or runtime files. Always ask the user to SSH into the Pi if you need to inspect runtime state

## Quick Reference

- **Setup**: See DEVELOPMENT.md → Setup section
- **Testing**: See DEVELOPMENT.md → Testing section
- **Common tasks**: See DEVELOPMENT.md → Troubleshooting & Code Quality Standards
- **Code structure**: See DEVELOPMENT.md → Project Structure
- **Window logic**: CRITICAL - See const.py:38-43 and test_coordinator.py for edge cases
- **Configuration validation**: See config_flow.py:107-173


