#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;

&init_config();

# Set content type
print "Content-Type: text/plain\n\n";

# Get raw PM2 status
my @status_lines = `pm2 status --no-color 2>/dev/null`;
my $status_output = join("", @status_lines);

print $status_output || "PM2 not found or no processes running.";
