CREATE TABLE `sessions` (
	`id` text PRIMARY KEY NOT NULL,
	`version` text NOT NULL,
	`kind` text NOT NULL,
	`plain` integer NOT NULL,
	`skill` integer NOT NULL,
	`before` integer,
	`after` integer
);
