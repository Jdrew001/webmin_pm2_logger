#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;

&init_config();

&ui_print_header(undef, "PM2 Restart All", "", undef, 1, 1);

my $result = `pm2 restart all 2>&1`;

print &ui_subheading("Restarted all PM2 apps");
print &ui_textarea("result", $result, 10, 80, undef, 1);

print &ui_buttons_start();
print &ui_buttons_row([ "<a href='index.cgi'>Return to PM2 Manager</a>" ]);
print &ui_buttons_end();

&ui_print_footer("", "Return to module index");
