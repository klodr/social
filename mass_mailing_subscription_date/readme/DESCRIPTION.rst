Track mailing contacts' subscription dates to mailing lists.

Unlike the creation date displayed by core, this date is cleared when opting
out and renewed whenever opting in, including when already subscribed.
At creation, it is set to the current time unless ``opt_out`` is true.
A supplied subscription date is overridden at creation, as in version 14.

On first installation only, existing active subscriptions are initialized from
their creation date. Upgrading the module does not run this initialization.
